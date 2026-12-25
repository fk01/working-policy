#!/usr/bin/env python3
"""Do the two policies still go together? Run before every commit; GitHub runs it after every push.

    python3 -I check.py

files/ is the Working Policy of fk01's own apps. web/policy.md is the file readers of the page take home,
web/review.md the one beside it for the word `review`, web/changes.md what each version brought, shown on the
page. Exit 1 = something was forgotten, and what. It looks at seven things:

1. Numbers: every file of files/ says the same version, the web file the same first two numbers, and the list
   of versions starts with the web file's number and day and leaves none out.
2. Asking: without buttons both policies ask with the same five lines, and only `approve` or `deploy` is asked
   for. A word from before 4.6 stands only on a line that calls it old (คำเดิม). Several matters at once have a
   form of their own, in which each says as much as when it is asked alone, and every question says what
   happens until it is answered.
3. The card that asks to go live: the same buttons with the same line under each, in both policies.
4. Messages: the one that sends something to try has the same lines in both policies, and no message is longer
   than five lines.
5. `review`: fk01's text is the same in web/review.md and in files/docs/review.md, written against this
   version, and both policies send the agent to it.
6. Nothing in web/ that would break the page it is put into.
7. The page around every mockup: both policies name its parts in the same order, the page itself has them, the
   examples in its README can be read, and install.py brings every file of files/ into the apps. A page that
   went out does not change without a new number: seen where this copy has `origin/main`, as last fetched;
   elsewhere only that the page changed. How it behaves is tried by tests/mock-shell.cjs, in a browser.
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NUMBER = r"(\d+\.\d+(?:\.\d+)?)"
BLOCK = "files/CLAUDE.policy-block.md"
WEB = "web/policy.md"
NOTES = "web/changes.md"
FLOW = "files/docs/WORKFLOW.md"
REVIEW = "files/docs/review.md"
REVIEW_WEB = "web/review.md"
# every place that carries the number of files/
APPS = (
    (BLOCK, rf"^# WORKING POLICY — core v{NUMBER}$"),
    (FLOW, rf"^# WORKFLOW v{NUMBER} "),
    ("files/docs/WORKFLOW-UI.md", rf"^# WORKFLOW-UI v{NUMBER} "),
    ("files/docs/WORKFLOW-RELEASE.md", rf"^# WORKFLOW-RELEASE v{NUMBER} "),
    ("CHANGES.md", rf"^## {NUMBER} \("),
)
# how a chat without buttons asks: the same lines in both policies, in this order
ASK = ["ลองก่อน", "ถ้าโอเค พิมพ์", "พิมพ์แล้ว", "ถ้าไม่โอเค", "ยังไม่ตอบ"]
# what the last of them starts with: answer any time, the work waits for the answer, something real is lost meanwhile
UNTIL = ["ไม่รีบ", "งานหยุดรอ", "รีบ"]
# the lines of the message that sends something to try, in this order; the web file has one more, for a reader's own flow
TRY = ["ลองก่อน", "ควรรู้", "ยังไม่ตอบ"]
TRY_WEB = "คิดแทนไว้"
# where the messages of each policy stand, and how long one may be: a phone screen, with the question under it
MESSAGES = {FLOW: ('- "Try it" message', "\n## "), WEB: ("\n## ข้อความที่ agent ส่ง", "\n**ชวนเพื่อนลอง**")}
LINES = 5
# the only words the user is asked to type
WORDS = {"approve", "deploy"}
# how a project is reviewed: the user's own text, the same in both files. In files/ what only the apps need comes after it
REVIEW_TITLE = "รีวิวโปรเจกต์จากการใช้งานจริงและเสนองานถัดไป"
REVIEW_APPS = "\n## ในแอปที่ใช้ Working Policy"
# words and forms from before 4.6; only a line that says they are old may name them
OLD = re.compile(r"approve mockup|approve task|โอเคแล้วพิมพ์|[\"'`“]hold[\"'`”]")
# the page around every mockup: its parts, by the names that stand on it, in the order in which they stand there
SHELL = "files/design/mock-shell"
UI = "files/docs/WORKFLOW-UI.md"
MOCK_PARTS = ["เมนู", "ทำตามภาพ", "ลองกดเอง", "ตัวเลขที่ควรได้", "เงื่อนไข", "ตอบ"]
MOCK_STATES = ["รอคุณดู", "โอเคแล้ว", "ขึ้นเว็บจริงแล้ว"]
# the number in the head of the page, and what the page and back.js are at that number. A chat with an older number
# never puts its page over a newer one, so a page that went out ("deploy") and changes gets the next number here and there
MOCK_META = r'<meta name="mock-shell" content="(\d+)">'
MOCK_NUMBER = ("1", "e1d5e3836581118b")
MOCK_PAGE = {UI: ("\n## Mock page\n", "\n- It tells the user"), WEB: ("\n## หน้า mock\n", "\n**วิธีทำโครง**")}
# what ends or hides the rest of the page a text is put into
BREAKS = re.compile(r"</script|<!--", re.I)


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


def form(rel: str) -> list[str]:
    """What is wrong with how this policy asks the user when a chat has no buttons."""
    found = re.search(r"^ *👉 \*\*รอคุณ: .+\*\*\n((?: *- \*\*.+\n)+)", read(rel), flags=re.M)
    labels = re.findall(r"- \*\*(.+?):\*\*", found.group(1)) if found else []
    return [] if labels == ASK else [f"{rel} asks with the lines {labels}, it has to be {ASK}"]


def several(rel: str) -> list[str]:
    """What is wrong with how this policy asks when several matters wait at once and a chat has no buttons."""
    found = re.search(r"^ *👉 \*\*รอคุณ: <[^>]+> เรื่อง\*\*\n((?: *(?:\d\.|-) .+\n)+)\s*(.*)$", read(rel), flags=re.M)
    if not found:
        return [f"{rel} has no form for several matters at once"]
    left, items = [], re.split(r"^ *\d\. ", found.group(1), flags=re.M)[1:]
    rows = [re.findall(r"- \*\*(.+?):\*\*", item) for item in items]
    if len(rows) < 2 or rows[0] != TRY or any(row[-1:] != TRY[-1:] for row in rows):
        left.append(f"{rel}: several matters at once, each has to say as much as when it is asked alone, {TRY}: {rows}")
    if not re.match(r"ตอบทีเดียวได้ เช่น `1 \S+ 2 \S+`", found.group(2)):
        left.append(f"{rel}: several matters at once have to end with one answer to copy, they end with {found.group(2)!r}")
    return left


def until(rel: str) -> list[str]:
    """What is missing where this policy says how an unanswered question stands."""
    return [f"{rel} does not say what `{word}` means" for word in UNTIL if f"`{word}`" not in read(rel)]


def messages(rel: str) -> list[str]:
    """What is wrong with the messages of this policy: a missing or strange line in the one to try, or one too long."""
    start, end = MESSAGES[rel]
    part = read(rel).partition(start)[2].partition(end)[0]
    blocks = [[line.strip() for line in block.splitlines() if line.strip()] for block in re.findall(r"^ *```\n(.+?)^ *```", part, flags=re.M | re.S)]
    blocks = [block for block in blocks if "Execution Plan" not in block[0]]
    left = [f"{rel}: a message of {len(block)} lines, {LINES} are the most: {block[0][:60]}" for block in blocks if len(block) > LINES]
    labels = [[re.sub(r" <.+", "", label) for label in re.findall(r"^- \*\*(.+?):\*\*", "\n".join(block), flags=re.M)] for block in blocks]
    if TRY not in [[label for label in one if rel != WEB or label != TRY_WEB] for one in labels]:
        left.append(f"{rel}: no message with the lines {TRY}, there are {labels}")
    return left


def words(rel: str) -> list[str]:
    """Where this file asks for another word than the two, or still uses one from before 4.6."""
    left = []
    for number, line in enumerate(read(rel).splitlines(), 1):
        if OLD.search(line) and "คำเดิม" not in line:
            left.append(f"{rel}:{number} still uses a word or a form from before 4.6")
        _, asked, typed = line.partition("ถ้าโอเค พิมพ์:**")
        found = set(re.findall(r"[^\W\d_]+", typed.replace("หรือ", " ")))
        if asked and (not found or not found <= WORDS):
            left.append(f"{rel}:{number} asks to type {typed.strip()}, it can only be approve or deploy")
    return left


def live() -> list[str]:
    """What is different between the two cards that ask to go live: the buttons, their order, the line under each."""
    button = r"`[^`]+` [^·`|]+?"
    row = rf"({button}(?: · {button})+)"
    ours = re.search(rf"^ *- Go live, .+?: {row}\.", read(FLOW), flags=re.M)
    theirs = re.search(rf"^\| ขึ้นเว็บจริงไหม \| {row} \|$", read(WEB), flags=re.M)
    left = [f"{rel} has no card that asks to go live" for rel, card in ((FLOW, ours), (WEB, theirs)) if not card]
    if not left and ours.group(1) != theirs.group(1):
        left.append(f"the card that asks to go live: {FLOW} has {ours.group(1)!r}, {WEB} has {theirs.group(1)!r}")
    closed = [re.search(r"`deploy แต่ปิดไว้` ([^.|\n]+)", read(rel)) for rel in (FLOW, WEB)]
    if not all(closed) or closed[0].group(1).strip() != closed[1].group(1).strip():
        left.append(f"`deploy แต่ปิดไว้` does not say the same in {FLOW} and {WEB}: {[c and c.group(1) for c in closed]}")
    return left


def review(now: str) -> list[str]:
    """What is wrong with the text behind the word `review`."""
    missing = [f"{rel} is missing" for rel in (REVIEW, REVIEW_WEB) if not (ROOT / rel).exists()]
    if missing:
        return missing
    text, _, apps = read(REVIEW).partition(REVIEW_APPS)
    a, b = text.strip().splitlines(), read(REVIEW_WEB).strip().splitlines()
    left = []
    if a != b:
        at = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
        left.append(f"{REVIEW_WEB} and {REVIEW} review by different texts, from line {at + 1}: {(a + [''])[at][:60]!r}")
    if not b or b[0] != f"# {REVIEW_TITLE}":
        left.append(f"{REVIEW_WEB} does not start with its title")
    against = version(REVIEW_WEB, rf"เขียนเทียบกับ `policy\.md` {NUMBER}")
    if against != ".".join(now.split(".")[:2]):
        left.append(f"{REVIEW_WEB} is written against {against}, the policies are at {now}")
    if not apps.strip():
        left.append(f"{REVIEW} does not say where the apps' two test addresses are")
    if REVIEW_TITLE in read(WEB):
        left.append(f"{WEB} still holds the text of {REVIEW_WEB}, which is a file of its own")
    if "`review.md`" not in read(WEB):
        left.append(f"{WEB} does not lead to review.md")
    left += [f"{rel} does not lead to docs/review.md" for rel in (BLOCK, FLOW, "install.py", "INSTALL.md") if "docs/review.md" not in read(rel)]
    return left


def went_out(rel: str) -> str | None:
    """The file on `main` of GitHub, as this copy last fetched it; None without that branch, or when it is not there yet."""
    said = subprocess.run(["git", "-C", str(ROOT), "show", f"origin/main:{rel}"], capture_output=True, text=True, encoding="utf-8")
    return said.stdout if said.returncode == 0 else None


def mock_page() -> list[str]:
    """What is wrong with the page around every mockup, and which file of files/ the apps would not get."""
    left = []
    for rel, (start, end) in MOCK_PAGE.items():
        part = read(rel).partition(start)[2].partition(end)[0]
        for what, names in (("parts", MOCK_PARTS), ("states", MOCK_STATES)):
            found = re.findall(r"\*\*(.+?)\*\*" if what == "parts" else "|".join(names), part)
            told = list(dict.fromkeys(name for name in found if name in names))  # each where it is told first
            if told != names:
                left.append(f"{rel} tells the {what} of the mock page as {told}, they are {names}")
    names = [f"{SHELL}/index.html", f"{SHELL}/back.js"]
    page, before = [read(name) for name in names], [went_out(name) for name in names]
    left += [f"{SHELL}/index.html has no {name}" for name in MOCK_PARTS + MOCK_STATES if f"'{name}'" not in page[0]]
    number, now = re.findall(MOCK_META, page[0]), hashlib.sha256("".join(page).encode()).hexdigest()[:16]
    if before[0] and before != page and re.findall(MOCK_META, before[0]) == number:
        left.append(f"{SHELL}: the page on main has the number {''.join(number)} too, and is another one: give this one the next number")
    elif (number, now) != ([MOCK_NUMBER[0]], MOCK_NUMBER[1]):
        left.append(f"{SHELL}: index.html or back.js changed. The last one went out → the next number in the page; then MOCK_NUMBER = ({''.join(number)!r}, {now!r}) here")
    for example in re.findall(r"^```json\n(.+?)^```", read(f"{SHELL}/README.md"), flags=re.M | re.S):
        try:
            json.loads(example)
        except json.JSONDecodeError as e:
            left.append(f"{SHELL}/README.md: an example that cannot be read ({e}): {example.strip()[:60]!r}")
    installer = read("install.py")
    files = sorted(p.relative_to(ROOT / "files").as_posix() for p in (ROOT / "files").rglob("*") if p.is_file())
    return left + [f"install.py does not bring files/{rel} into the apps" for rel in files if f'"{rel}"' not in installer]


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
    for rel in (FLOW, WEB):
        left += form(rel) + several(rel) + until(rel) + messages(rel)
    for rel in (BLOCK, FLOW, "files/docs/WORKFLOW-UI.md", "files/docs/WORKFLOW-RELEASE.md", REVIEW, WEB, REVIEW_WEB):
        left += words(rel) if (ROOT / rel).exists() else []
    left += live() + review(web) + mock_page()
    left += [f"{rel} contains {bad}, which breaks the page it is put into" for rel in (WEB, REVIEW_WEB, NOTES) if (ROOT / rel).exists() for bad in BREAKS.findall(read(rel))]

    print(f"Working Policy {apps} · web file {web} · {'NOT DONE' if left else 'ok'}")
    for line in left:
        print(" -", line)
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
