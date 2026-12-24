#!/usr/bin/env python3
"""Do the two policies still go together? Run before every commit; GitHub runs it after every push.

    python3 -I check.py

files/ is the Working Policy of fk01's own apps, web/policy.md the file readers of the page take home.
The first two numbers of their versions are the same, always; CLAUDE.md says what they mean.
Exit 1 = something was forgotten, and what.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NUMBER = r"(\d+\.\d+(?:\.\d+)?)"
BLOCK = "files/CLAUDE.policy-block.md"
WEB = "web/policy.md"
# every place that carries the number of files/
APPS = (
    (BLOCK, rf"^# WORKING POLICY — core v{NUMBER}$"),
    ("files/docs/WORKFLOW.md", rf"^# WORKFLOW v{NUMBER} "),
    ("files/docs/WORKFLOW-UI.md", rf"^# WORKFLOW-UI v{NUMBER} "),
    ("files/docs/WORKFLOW-RELEASE.md", rf"^# WORKFLOW-RELEASE v{NUMBER} "),
    ("CHANGES.md", rf"^## {NUMBER} \("),
)


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def version(rel: str, pattern: str) -> str:
    """The first version written that way in the file, or "none"."""
    m = re.search(pattern, read(rel), flags=re.M)
    return m.group(1) if m else "none"


def main() -> int:
    apps = version(BLOCK, rf"^Policy version: {NUMBER} \(")
    web = version(WEB, rf"^เวอร์ชัน {NUMBER} · ")
    left = [
        f"{rel} says {v}, 'Policy version' in {BLOCK} says {apps}"
        for rel, v in ((rel, version(rel, pattern)) for rel, pattern in APPS)
        if v != apps
    ]
    if web.split(".")[:2] != apps.split(".")[:2]:
        left.append(f"{WEB} says {web}, the Working Policy says {apps}: a rule changed in one of them only")
    left += [f"{WEB} contains {bad}, which breaks the page it is put into" for bad in ("</script", "<!--") if bad in read(WEB)]

    print(f"Working Policy {apps} · web file {web} · {'NOT DONE' if left else 'ok'}")
    for line in left:
        print(" -", line)
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
