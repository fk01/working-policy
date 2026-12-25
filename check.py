#!/usr/bin/env python3
"""Do the two policies still go together? Run before every commit; GitHub runs it after every push.

    python3 -I check.py

files/ is the Working Policy of fk01's own apps, web/policy.md the file readers of the page take home,
web/changes.md what each version brought, shown on the page. The first two numbers of the versions are the
same, always; CLAUDE.md says what they mean. Both policies ask the user in one form, with two words, and
review a project by the same text. Exit 1 = something was forgotten, and what.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NUMBER = r"(\d+\.\d+(?:\.\d+)?)"
BLOCK = "files/CLAUDE.policy-block.md"
WEB = "web/policy.md"
NOTES = "web/changes.md"
FLOW = "files/docs/WORKFLOW.md"
REVIEW = "files/docs/review.md"
# every place that carries the number of files/
APPS = (
    (BLOCK, rf"^# WORKING POLICY — core v{NUMBER}$"),
    (FLOW, rf"^# WORKFLOW v{NUMBER} "),
    ("files/docs/WORKFLOW-UI.md", rf"^# WORKFLOW-UI v{NUMBER} "),
    ("files/docs/WORKFLOW-RELEASE.md", rf"^# WORKFLOW-RELEASE v{NUMBER} "),
    ("CHANGES.md", rf"^## {NUMBER} \("),
)
# how a chat without buttons asks: the same lines in both policies, in this order
ASK = ["ลองก่อน", "ถ้าโอเค พิมพ์", "พิมพ์แล้ว", "ถ้าไม่โอเค"]
# how a project is reviewed: the user's own text, the same in both policies. In files/ it is a file of its own, and what only the apps need comes after it
REVIEW_TITLE = "รีวิวโปรเจกต์จากการใช้งานจริงและเสนองานถัดไป"
REVIEW_APPS = "\n## ในแอปที่ใช้ Working Policy"
# words and forms from before 4.6; only a line that says they are old may name them
OLD = re.compile(r"approve mockup|approve task|โอเคแล้วพิมพ์")


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def version(rel: str, pattern: str) -> str:
    """The first version written that way in the file, or "none"."""
    m = re.search(pattern, read(rel), flags=re.M)
    return m.group(1) if m else "none"


def parts(number: str) -> tuple[int, ...]:
    return tuple(int(n) for n in number.split("."))


def notes(web: str) -> list[str]:
    """What is wrong with the list of versions: the newest is the one of the web file, none is missing, none empty."""
    if not (ROOT / NOTES).exists():
        return [f"{NOTES} is missing"]
    text = read(NOTES)
    entries = re.findall(rf"^## {NUMBER} · (.+)$", text, flags=re.M)
    numbers = [number for number, _ in entries]
    day = re.search(rf"^เวอร์ชัน {NUMBER} · (.+?) · ", read(WEB), flags=re.M)
    left = []
    if not entries or not day or entries[0] != (web, day.group(2)):
        left.append(f"{NOTES} starts with {' · '.join(entries[0]) if entries else 'nothing'}, {WEB} is {web} · {day.group(2) if day else '?'}")
    if any(parts(a) <= parts(b) for a, b in zip(numbers, numbers[1:])):
        left.append(f"{NOTES}: the newest comes first, each version once")
    left += [f"{NOTES} has nothing on {number}" for number in re.findall(rf"^## {NUMBER} \(", read("CHANGES.md"), flags=re.M) if number not in numbers]
    left += [f"{NOTES} says nothing under {part.split(' ')[0]}" for part in re.split(r"^## ", text, flags=re.M)[1:] if not re.search(r"^- \S", part, flags=re.M)]
    return left


def ask(rel: str) -> list[str]:
    """What is wrong with how this policy asks the user when a chat has no buttons."""
    form = re.search(r"^ *👉 \*\*รอคุณ: .+\*\*\n((?: *- \*\*.+\n)+)", read(rel), flags=re.M)
    labels = re.findall(r"- \*\*(.+?):\*\*", form.group(1)) if form else []
    left = [] if labels == ASK else [f"{rel} asks with the lines {labels}, it has to be {ASK}"]
    for number, line in enumerate(read(rel).splitlines(), 1):
        if OLD.search(line) and "คำเดิม" not in line:
            left.append(f"{rel}:{number} still uses a word or a form from before 4.6")
    return left


def review() -> list[str]:
    """What is wrong with the text behind the word `review`: it is there, the same in both, installed, and the core sends the agent to it."""
    if not (ROOT / REVIEW).exists():
        return [f"{REVIEW} is missing"]
    text, _, apps = read(REVIEW).partition(REVIEW_APPS)
    part = re.search(rf"^#(# {REVIEW_TITLE}\n.*?)(?=^## |\Z)", read(WEB), flags=re.M | re.S)
    own = re.sub(r"^#(?=#)", "", part.group(1), flags=re.M).strip() if part else ""
    left = []
    if own != text.strip():
        a, b = text.strip().splitlines(), own.splitlines()
        at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        left.append(f"{WEB} and {REVIEW} review by different texts, from line {at + 1}: {(a + [''])[at][:60]!r}")
    if not apps.strip():
        left.append(f"{REVIEW} does not say where the apps' two test addresses are")
    left += [f"{rel} does not lead to docs/review.md" for rel in (BLOCK, FLOW, "install.py", "INSTALL.md") if "docs/review.md" not in read(rel)]
    return left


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
    left += notes(web)
    for rel in (BLOCK, REVIEW, "files/docs/WORKFLOW-UI.md", "files/docs/WORKFLOW-RELEASE.md"):
        left += [line for line in ask(rel) if " asks with " not in line]
    left += ask(FLOW) + ask(WEB) + review()
    left += [f"{rel} contains {bad}, which breaks the page it is put into" for rel in (WEB, NOTES) if (ROOT / rel).exists() for bad in ("</script", "<!--") if bad in read(rel)]

    print(f"Working Policy {apps} · web file {web} · {'NOT DONE' if left else 'ok'}")
    for line in left:
        print(" -", line)
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
