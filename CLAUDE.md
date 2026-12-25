# working-policy — maintainer notes

This repo is the single source of two policies (fk01, 2026-12-24). It is not itself governed by either.

| Where | Whose agent reads it | How it gets there |
|---|---|---|
| `files/` — the Working Policy | fk01's own, in every app | installed into each repo, INSTALL.md |
| `web/policy.md` — the web file | a reader's, in a project of their own | the load button of the page (repo fk01/ai-worth-it) takes it from `main` here |
| `web/changes.md` — what each version brought | nobody's: it is for people | the page shows it when its version number (top right) is pressed, and takes it from `main` here too |

- Reply in Thai; English for technical terms. Keep replies short.
- Never edit a copy inside another repo; change it here. The Working Policy is then reinstalled there with the one-line command in README.md.
- Keep this repo public: the apps and the page read it without signing in. So no name of a real app, address, key or customer data in it.
- Every rule explains itself in full, where it stands. Never "like in app X", never a link to another project as the pattern (fk01, 2026-12-25: "อย่าไปอ้างอิงตาม project อื่นแบบนี้เด็ดขาด"). A pattern found in an app → write down here what it looks like and how it is made.
- The text behind the word `review` is fk01's own (2026-12-25: "เอาไปเก็บเป็น review.md ในทุกโปรเจกต์ได้เลยไหม"): the first part of `files/docs/review.md`, and word for word the last section of `web/policy.md`. Change it only when fk01 says so, in both; after an answer of fk01 that changes a word everywhere, it changes there too and nothing else does. What an agent needs to know in the apps (where the two test addresses are, tools, keys) comes after it, under "ในแอปที่ใช้ Working Policy", in the apps' file alone.

## A rule changes → both files and the page, in one go
fk01 says it once, in any chat, and both files get it in the same commit. The page (repo fk01/ai-worth-it) follows in the same job, and one "deploy" brings up all of it.
1. Find the rule in both files and change it in both: the same rule, each in its own words. The web file is in Thai, for somebody who has never seen this repo; keep fk01, our apps and our skills out of its text.
   - Only a plan (⚪ in the web file) → the web file alone. fk01 starts using it in the apps → into `files/`, and its mark changes in the same commit.
   - Nothing to change in one of them (see "Different on purpose") → that one still gets the new number.
2. Numbers. x.y belongs to the rules and is the same in both files, always: a rule of the Working Policy changes → x.y goes up in both. In the web file it says "checked against this version of the Working Policy". A third number (x.y.z) is for wording, tooling and what only one file has, and stands in that file alone, so a better sentence for readers sends no update to the apps. After x.9 comes (x+1).0, never x.10: installed copies may read 3.10 as older than 3.9.
   - `files/`: `Policy version: X (YYYY-MM-DD)` and the title in `files/CLAUDE.policy-block.md`, the titles of `files/docs/WORKFLOW*.md`, and an entry at the top of `CHANGES.md` listing each rule changed, one line each.
   - `web/policy.md`: its third line, number and Thai date. Not in `CHANGES.md`, which goes into the apps' update PRs; the commit message says what changed.
   - `web/changes.md`: every number that `web/policy.md` ever has gets an entry on top, with the same number and day, a third number too (fk01, 2026-12-25: "เขียนบอก แต่ละ version อัพเดทอะไรลงมา note"). One to three lines in plain Thai on what is different for somebody who reads the page: no file names, no names of apps. Older entries stay; a rule that was changed back later says so in brackets.
3. `python3 -I check.py` exits 0. It fails when the numbers do not belong together, when `web/changes.md` does not start with the number and day of the web file, or when the two files ask the user in different forms, with other words than `approve` and `deploy`, or review a project by different texts; GitHub runs it again after every push. `files/` changed → also check that `install.py` still works: in a scratch git repo run `python3 -I <this repo>/install.py` and confirm it exits 0.
4. The page tells the same rules in its own words and pictures, and it always changes with them (fk01, 2026-12-25: "อย่าลืมว่าทุกครั้งที่มีการอัพเดทต้องอัพเดท ลงเว็บเสมอๆนะ"): on a branch of fk01/ai-worth-it change every place that tells this rule, build the page with this file and run its tests (how: the CLAUDE.md there). One of them fails until the page has followed, or its list says why there is nothing to tell. Not possible from this chat → push nothing to main; tell fk01 in one line what is missing.
5. Nothing goes to main before fk01 says "deploy" (fk01 chose "รอ deploy ทุกครั้ง" on a card, 2026-12-25). A push to main is live at once: the load button of the page serves the web file from it, and the apps update themselves from `files/`. Until then the change waits here on a branch with the same name as the page's, the version in the commit message. The test address of the page's branch is built with the file of that branch, so fk01 tries the rule and the page together. It is read once, at that build: push here first, then the page's branch, and after a later change here build the page's branch again. Before fk01 is asked to try, look which file the test address has: the number, and the text too, because a later one can stand under the same number. No PR of its own in this repo: the page's PR names the branch.
6. After "deploy": push the branch to main here, then merge the page's PR, then publish the page on claude.ai. The button on the site finds the new file by itself within minutes; the copy on claude.ai has it only after it is published again. The job is finished when both addresses tell the new rule. Then delete the branch in both repos: a later one of the same name would bring the old file back to the test address.

## Different on purpose: do not level out
- Only in the web file: plans (⚪), a second `approve` after the first try, because a reader's job goes from its own task site to the test site (the apps ask for `deploy` right after trying), the question "ให้คนลองด้วยไหม", the tools to connect, how a reader keeps the file up ("หลังจากวันแรก", the words for Project instructions, the table "กฎที่เปลี่ยนเอง"; the apps have INSTALL.md and auto-update for that), the list of 9 things every app has (rules in both files: the two sites, the admin page, and what a guide looks like and how it is made; only the web file asks every app for a user guide), its messages and glossary, and one way of checking for every job.
- Only in `files/`: tiers S/M/L and models (so the Execution Plan, which both files ask for in one form, has the lines Tier and Model / Effort in the apps, and ความเสี่ยง in their place in the web file), skills and tools by name, capability check, the strict away mode, install and auto-update.

## Limits
- `files/CLAUDE.policy-block.md` stays wrapped in the BEGIN/END markers and under ~65 lines; detail goes to `files/docs/WORKFLOW.md`, or to `WORKFLOW-UI.md` / `WORKFLOW-RELEASE.md` when only some tasks need it. `review.md` is read only when the user types `review`.
- Never add a `model` field to `files/.claude/agents/reviewer.md`; models follow the app's settings.
