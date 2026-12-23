#!/usr/bin/env python3
"""Install or upgrade the Working Policy in the current repo. Run from the repo root.

    python3 /path/to/unzipped/install.py

Idempotent: replaces only the marked policy block in CLAUDE.md (keeps Project facts /
Project notes), replaces docs/WORKFLOW*.md, .claude/agents/reviewer.md (keeping its
`model:` line) and design/base.DESIGN.md, merges
.claude/settings.json permissions without duplicates. Makes no git changes.
"""
import json
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "files"
ROOT = Path.cwd()
REVIEWER = ".claude/agents/reviewer.md"
WHOLE_FILES = ("docs/WORKFLOW.md", "docs/WORKFLOW-UI.md", "docs/WORKFLOW-RELEASE.md", REVIEWER, "design/base.DESIGN.md")
BEGIN = "<!-- BEGIN WORKING POLICY -->"
END = "<!-- END WORKING POLICY -->"
MERGE_LINE = '- Merge: auto ("hold" pauses a PR, "M" releases it; write "manual (M)" here to require M on every PR)'
TEST_SITE_LINE = "- Test site: <needed / not needed yet — why (date); if needed, form: preview or own site, and its URL>"
TEMPLATE_TAIL = f"""
## Project facts (edit per repo)
- Mockup artifact: <URL or (none yet)>
- Preview: <platform and how the PR preview URL appears>
{TEST_SITE_LINE}
- Tests: <command>
{MERGE_LINE}

## Project notes
"""


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def write(p: Path, s: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8")


def frontmatter_model(text: str) -> str:
    """The repo's own `model:` line in an agent file's frontmatter, or ""."""
    fm = re.match(r"---\n(.*?)\n---\n", text, flags=re.S)
    m = re.search(r"^model:.*$", fm.group(1), flags=re.M) if fm else None
    return m.group(0).rstrip() if m else ""


def main() -> int:
    if not (ROOT / ".git").exists():
        print(f"ERROR: {ROOT} is not a git repo root. cd to the repo root first.")
        return 1
    for rel in ("CLAUDE.policy-block.md", *WHOLE_FILES, ".claude/settings.json"):
        if not (SRC / rel).exists():
            print(f"ERROR: {rel} missing next to install.py")
            return 1

    changes = []
    block = read(SRC / "CLAUDE.policy-block.md").strip("\n")
    version = re.search(r"Policy version: ([\d.]+)", block).group(1)
    old_version = "none"

    # 1. CLAUDE.md
    claude = ROOT / "CLAUDE.md"
    if claude.exists():
        text = read(claude)
        m = re.search(r"Policy version: ([\d.]+)", text) or re.search(r"# WORKING POLICY[^\n]*?v([\d.]+)", text)
        old_version = m.group(1) if m else "unversioned"
        if BEGIN in text and END in text:
            pre, rest = text.split(BEGIN, 1)
            _, post = rest.split(END, 1)
            new = pre + block + post
            changes.append("CLAUDE.md: policy block replaced")
        elif "# WORKING POLICY" in text and "## Project facts" in text:
            i, j = text.index("# WORKING POLICY"), text.index("## Project facts")
            new = text[:i] + block + "\n\n" + text[j:]
            changes.append("CLAUDE.md: unmarked policy replaced with the marked block")
        else:
            new = block + "\n" + TEMPLATE_TAIL + text
            changes.append("CLAUDE.md: policy block added on top; existing content kept under Project notes")
        if "- Merge word:" in new:
            new = re.sub(r"^- Merge word:.*$", MERGE_LINE, new, flags=re.M)
            changes.append("CLAUDE.md: 'Merge word: M' line changed to 'Merge: auto'")
        if "## Project facts" in new and not re.search(r"^- Test site:", new, flags=re.M):
            head, facts = new.split("## Project facts", 1)
            anchor = re.search(r"^- Preview:.*$", facts, flags=re.M) or re.search(r"^[^\n]*$", facts, flags=re.M)
            new = head + "## Project facts" + facts[:anchor.end()] + "\n" + TEST_SITE_LINE + facts[anchor.end():]
            changes.append("CLAUDE.md: 'Test site' line added to Project facts")
        if "## Project notes" not in new:
            new = new.rstrip("\n") + "\n\n## Project notes\n"
            changes.append("CLAUDE.md: Project notes section added")
    else:
        new = block + "\n" + TEMPLATE_TAIL
        changes.append("CLAUDE.md: created")
    write(claude, new)

    # 2-3. workflow files, reviewer agent, design base: whole-file replace
    for rel in WHOLE_FILES:
        existed = (ROOT / rel).exists()
        new = read(SRC / rel)
        note = ""
        if rel == REVIEWER and existed:
            model = frontmatter_model(read(ROOT / rel))
            if model:
                new = new.replace("\n---\n", f"\n{model}\n---\n", 1)
                note = f" (kept '{model}')"
        write(ROOT / rel, new)
        changes.append(f"{rel}: {'replaced' if existed else 'created'}{note}")

    # 4. settings.json: merge permissions, keep repo entries, no duplicates
    src = json.loads(read(SRC / ".claude/settings.json"))
    dst_p = ROOT / ".claude/settings.json"
    settings_existed = dst_p.exists()
    if settings_existed:
        try:
            dst = json.loads(read(dst_p))
        except json.JSONDecodeError as e:
            print(f"ERROR: .claude/settings.json is not valid JSON ({e}); fix it, then rerun.")
            return 1
    else:
        dst = {}
    perms = dst.setdefault("permissions", {})
    added = 0
    for key in ("allow", "deny"):
        cur = perms.setdefault(key, [])
        for item in src["permissions"][key]:
            if item not in cur:
                cur.append(item)
                added += 1
    write(dst_p, json.dumps(dst, indent=2, ensure_ascii=False) + "\n")
    changes.append(f".claude/settings.json: {'merged' if settings_existed else 'created'} ({added} entries added)")

    print(f"Working Policy {version} installed in {ROOT} (previous: {old_version})")
    for c in changes:
        print(" -", c)
    facts = read(claude)
    if any(ph in facts for ph in ("<command>", "<URL or (none yet)>", "<platform", "<needed / not")):
        print("TODO: Project facts in CLAUDE.md still have placeholders — fill them from the repo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
