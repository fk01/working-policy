#!/usr/bin/env python3
"""Install or upgrade the Working Policy in the current repo. Run from the repo root.

    python3 /path/to/unzipped/install.py

Idempotent: replaces only the marked policy block in CLAUDE.md (keeps Project facts /
Project notes), replaces docs/WORKFLOW*.md, docs/review.md, .claude/agents/reviewer.md
(keeping its `model:` line), design/base.DESIGN.md and design/mock-shell/, merges
.claude/settings.json permissions without duplicates and takes out the ones the policy
no longer pre-allows. Makes no git changes.
"""
import json
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "files"
ROOT = Path.cwd()
REVIEWER = ".claude/agents/reviewer.md"
WHOLE_FILES = (
    "docs/WORKFLOW.md", "docs/WORKFLOW-UI.md", "docs/WORKFLOW-RELEASE.md", "docs/review.md", REVIEWER, "design/base.DESIGN.md",
    "design/mock-shell/index.html", "design/mock-shell/back.js", "design/mock-shell/README.md",
)
BEGIN = "<!-- BEGIN WORKING POLICY -->"
END = "<!-- END WORKING POLICY -->"
GOES_LIVE_LINE = '- Goes live by itself: nothing, every job waits for "deploy" (only the user opens a risk level, WORKFLOW §8; write it here with the date)'
RETIRED_ALLOW = ("Bash(gh pr merge:*)",)  # merging can go live, so it is not pre-allowed
TEST_SITE_LINE = "- Test site: <lasting address of the test Worker and where its code is kept, never the code, or (none yet)>"
TEMPLATE_TAIL = f"""
## Project facts (edit per repo)
- Mockup artifact: <URL or (none yet)>
- Preview: <platform and how the PR preview URL appears>
{TEST_SITE_LINE}
- Admin page: <address and how to sign in, never the password, or (none yet)>
- Tests: <command>
{GOES_LIVE_LINE}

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


def replace_merge_line(text: str) -> tuple[str, str]:
    """Swap the old `- Merge:` line in Project facts for GOES_LIVE_LINE; also return the old line, or ""."""
    section = re.search(r"^## Project facts.*?(?=^## |\Z)", text, flags=re.M | re.S)
    if not section:
        return text, ""
    facts = section.group(0)
    old = re.search(r"^- Merge(?: word)?:.*\n?", facts, flags=re.M)
    if not old:
        return text, ""
    line = "" if re.search(r"^- Goes live by itself:", facts, flags=re.M) else GOES_LIVE_LINE + "\n"
    facts = facts[:old.start()] + line + facts[old.end():]
    return text[:section.start()] + facts + text[section.end():], old.group(0).strip()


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
        new, old_merge = replace_merge_line(new)
        if old_merge:
            changes.append(f"CLAUDE.md: Project facts now say what goes live by itself, in place of: {old_merge}")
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

    # 2-3. workflow files, reviewer agent, design base, the page around every mockup: whole-file replace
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
    retired = [item for item in perms["allow"] if item in RETIRED_ALLOW]
    perms["allow"] = [item for item in perms["allow"] if item not in RETIRED_ALLOW]
    write(dst_p, json.dumps(dst, indent=2, ensure_ascii=False) + "\n")
    note = f", no longer pre-allowed: {', '.join(retired)}" if retired else ""
    changes.append(f".claude/settings.json: {'merged' if settings_existed else 'created'} ({added} entries added{note})")

    print(f"Working Policy {version} installed in {ROOT} (previous: {old_version})")
    for c in changes:
        print(" -", c)
    facts = read(claude)
    if any(ph in facts for ph in ("<command>", "<URL or (none yet)>", "<platform", "<needed / not", "<lasting address", "<address and how")):
        print("TODO: Project facts in CLAUDE.md still have placeholders — fill them from the repo.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
