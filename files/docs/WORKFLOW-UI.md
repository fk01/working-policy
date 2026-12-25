# WORKFLOW-UI v4.7 — read for every visible UI change, before the mockup, and before making a guide

Part of docs/WORKFLOW.md; "§" numbers point there, "core §" to CLAUDE.md.

## Mockups & artifacts
- Every visible UI change (new screen, flow, layout, copy, colour, spacing, single component) gets a mockup first; the user approves it; implementation follows it exactly. It stands on the project's mock page (below).
- UI design loop (every mockup and every visible UI change; the user never has to name a skill or command):
  1) impeccable — the agent lets impeccable route to the command(s) the request needs (e.g. critique, layout/arrange, distill for clutter and repeated information, clarify for copy, adapt for mobile, audit for accessibility) and applies them within the base.
  2) look — design critique from screenshots (below); fix what it finds.
  3) measure — layout-grid `check_layout.py` at 375/768/1200 until PASS (UX check, below).
  4) gate 1.
  Copy-only or colour-only tweaks may skip step 1. Implementation follows the approved mockup exactly; steps 2–3 run again on the real screens before the PR. Nothing may change scope or override an approved mockup: such findings are reported, not applied. The loop is for the app's own screens; the mock page around them is ready made.
- One artifact per project, always the same ID and URL (in CLAUDE.md). None yet → ask before creating it. Mockup = the app's screens as interactive HTML; never a screenshot, photo or generated image.
- Design baseline — `design/base.DESIGN.md` (installed and replaced by the policy; never edit it in a project) is the default for every UI decision: color roles, Thai-aware type scale, spacing, shape, depth, components and Do/Don't. The project's `DESIGN.md` records only its brand (accent and other color values, fonts, light/dark theme, imagery) and deliberate deviations, each with one line of why. No project DESIGN.md yet → create one that states the brand values and says "everything else: design/base.DESIGN.md". Precedence: layout-grid numbers and accessibility > project DESIGN.md > base > impeccable's defaults. impeccable works within the base; a skill suggestion that contradicts it → report, do not apply. Never copy Apple's fonts, logos, imagery or copy.
- Real-app mockups — every mockup must look like the real app, never a from-scratch imitation:
  - Existing screen: open the real page (dev server or production), capture its rendered HTML with the computed/linked CSS, real fonts and the data shown, put that capture in the mockup, then apply only the proposed changes on top. Make it clickable for the changed flow with small scoped JS; app JS is not copied.
  - New screen: build it inside the real app's shell (real header, nav, footer captured as above) using the app's own CSS and tokens, with realistic data taken from the app (no lorem ipsum, no invented brand).
  - web-artifacts-builder screens follow the same rule: import the captured CSS and tokens, reuse the app's real markup structure, and match the captured screen before changing anything.
  - Before showing it: screenshot the real screen and the mockup's unchanged parts side by side; any visible difference that is not part of the proposal → fix it.
- Preview mode (user says "preview" for the task, the change needs real data, real JS or real performance to judge, or the session has no artifact tool): skip the mockup; implement on the task branch, deploy the branch preview, and gate 1 = the user's approval of that preview on a real device. Nothing merges before that approval; rejected → revise on the branch or close it without merging. Gate 2 is then the same preview after review fixes. Nothing is added to the page, because it is the real app: its guide stands where the one for a change to try stands (Picture guide, below).
- web-artifacts-builder: an app screen that needs heavy state, routing or many components may be built with that skill (React + Tailwind + shadcn). Its bundle is the file of that screen (`<number>/new.html`) and stands on the mock page like any other, in a frame of its own, so its CSS touches nothing else; it keeps nothing in the browser, which all screens there share (README, "The app's screens"). The source stays out of the artifact. Use it only when plain HTML would be clearly worse; say why in the Execution Plan. Standalone artifacts outside the project mockup (tools, dashboards) may use the skill freely.
- Mockups exist only in app sessions. A session without an artifact tool (terminal Claude Code) uses preview mode, unless the user prefers to make the mockup in the app first.
- Cannot keep the same artifact or URL → stop and tell the user before anything else.

## Mock page
One page around every mockup, the same in every project: whoever opens one finds everything where it was the last time, and only the app inside is different. It is ready made in `design/mock-shell/` (installed and replaced by the policy): `index.html`, `back.js`, and `README.md` with every field. A mockup is data, pictures and app screens beside a copy of it, made in a folder outside the repo and kept in the artifact alone. Never build a mock page of your own; never change or restyle this one in a project. The folder is not on this job's branch, because the policy's install PR still waits for its "deploy" → take it from that PR's branch, or from fk01/working-policy, `files/design/mock-shell/`.
- What stands on it, always in this order. A part the job does not need is left out; nothing changes its place:
  1) **เมนู** — every mockup of the project under the one link: รอคุณดู on top, then โอเคแล้ว, then ขึ้นเว็บจริงแล้ว. Computer: a column on the left. Phone: behind the key เมนู.
  2) **Keys** that stay in sight and lead to the parts: ทำตามภาพ, ลองกดเอง, ตอบ.
  3) **Head** — the app, the name of the mockup, its state, number and date, why it is made in one sentence, and that the data is made up.
  4) **ทำตามภาพ** — the picture guide (below).
  5) **ลองกดเอง** — the app's screens, to press: แบบเดิม beside แบบใหม่ where two phone screens fit, else one key apart; a key for each case, for phone or computer size, เริ่มใหม่, and เปิดเต็มจอ.
  6) **ตัวเลขที่ควรได้** — a short table — and **เงื่อนไข** — a line each.
  7) **ตอบ** — what to do when it is fine, when something should change, and when there is no time now.
- It tells the user what to do with it. A mockup that only looks like the app leaves them guessing what changed:
  - The first line of the guide says how many screens there are and which ones hold something new. Its pictures are the mockup's own screens.
  - Something to type → the step says what: a value that works, then one that must be refused.
  - What is new carries the number of its step on the screen under ลองกดเอง too, so nobody has to scroll and search.
  - A small change with a single press, or with nothing to press → a guide of one picture.
  - Page, guide and numbers belong to the mockup: they are never implemented, and do not count as a difference when it is compared with the real screen.
  - The message that sends it says its number, what is new and how many screens there are to follow; its link opens this mockup, not the list (§9, mockup form).
- How to make one:
  1) Read `mocks.json` in the live artifact: the mockup takes the next number, a line on top (state `wait`) and a folder of that number.
  2) Write the app's screens: a file for the new one, a file for the old one; the cases come in through the address.
  3) Walk them, take the pictures, note the boxes (Picture guide, "How to make it"), and write `mock.json`.
  4) Look at the page at 375px and on a desktop width, follow the guide once, press every key under ลองกดเอง and every new line of the menu.
  5) Publish that folder and `mocks.json`, and the two files of the page when they are not there yet or their number (`mock-shell` in the head) is higher than the one in the artifact, never when it is lower. Everything else there stays as it is.
- A mockup that waits is corrected in place, under its number: the user's link stays right and the menu short. From `approve` on (state `ok`) it is never touched again; its job is live and verified → state `live`. That screen changes once more → a new mockup: from the real page of that day, or, when it was tried and is not right yet, from the screen that was tried. The user drops it → its line leaves the menu.
- Several proposals for one thing → one mockup with a key for each, the recommended one first. The card has a button for each, by the same name (§9); pressing it is the `approve` for that one.
- The artifact has another page as `index.html` (the mockups from before, or a chat that still works by older rules) → it is never lost: it stays, byte for byte, under a name of its own (`old.html`, the next time `old-2.html`) with one line in the menu, and the two files take its place in the same publish. One in it that still waits for an answer has a line of its own under รอคุณดู. Older mockups are never rebuilt, and the numbers go on from theirs.
- The job needs something this page cannot show → tell the user; the page is changed in the policy's own repo, for every project at once.

## Picture guide
Every guide is told in pictures, screen by screen, never in words alone: the one of a mockup, the one for a change to try, and the app's own manual. Whoever follows it only looks, presses and goes on to the next picture.
- The form:
  - One picture for one press, in the order it happens (typing into a field counts as a press; a form filled in at one go is one picture, the frame around its fields): the app's own screen as it looks just before that press, with made-up data, at the size it is used at. Never a drawing of it, never two presses in one picture.
  - Above it, its number and the press in a few words, with the button's name exactly as on the screen: "2 กด ใส่ตะกร้า". One short line more only when it helps: what to type, "ไม่ต้องโอนจริง".
  - On it, a red frame around the one thing to press, and from that frame a red line with an arrow to the next picture. The line runs over no other button and no words: something stands beside the frame → it leaves under it. A crowded screen → cut to the part around the thing to press, or everything else is faded.
  - What is new, or must be seen → that step is green and says it: "ของใหม่: …", "ต้องเห็น …". Nothing to press there → "ดูอย่างเดียว".
  - Another person, page or device → a band across with its name, and a button that opens it: "ไปที่หน้าครัว".
  - The first line says how to follow it and how long it is: "กดตรงกรอบแดง แล้วตามเส้นไปจอถัดไป มี 6 จอ". The last box says "จบแล้ว" and what to do then: go back to the chat and answer there (`approve` or `deploy`), or say the number of the screen that was different. On the mock page its keys lead to ลองกดเอง and to ตอบ, which says this.
  - Phone: pictures under each other. Computer: in rows, and the line goes on to the next row. Every step is seen without opening anything.
- How to make it:
  1) One guide shows one thing from start to end. It starts at the screen nearest to the change; opening the app and signing in are in it only when they changed.
  2) Walk it with Playwright on the test site (a mockup: on its own screens). At every step read where the button is (its box), take the picture, then press. A step that does not work is fixed first, never left out.
  3) Draw frame, number and line over the pictures from those boxes, in HTML or SVG, so that nothing is placed by eye; the mock page draws them by itself from the boxes in `mock.json`. The words of the step are the picture's alt text.
  4) Look at it at 375px and on a desktop width like somebody who has never seen the app, and follow it once.
  5) A screen changed → its pictures are taken again before the guide is sent or released. A picture that differs from the app is a bug.
- Where it stands:
  - Mockup → under ทำตามภาพ on the mock page (above).
  - A change to try → a number of its own on the mock page, "ลอง: <what>": the pictures come from the test site, and under ลองกดเอง stands the key that opens it (`try.link`); no artifact tool → the pictures go with the message, in order and numbered. Somebody else has to follow it → check that they can open it, else give the user the pictures as files to pass on. Asking others whether a thing is easy to find → tell them the goal only, and send the guide when they are stuck.
  - The app's own manual, when it has one → in the app, with pictures from the test site. It opens with who is reading (customer, staff, owner), then a list "อยากทำอะไร"; each line opens the guide of that one thing. It says plainly what does not work yet. A manual in words gets this form topic by topic, when a topic is changed anyway; it is never rewritten unasked.

## Design critique and UX check
- Design critique (look before measuring) — every visible UI change and every mockup, before the UX check: screenshot each changed screen at 375px (plus 768 and 1200px when the layout changes) and critique it as a designer and as a first-time user: what looks wrong, crooked, muddy, cluttered or confusing; background bleeding through overlays; disabled states that look broken; placeholders styled like values; missing states (today, selected, empty, loading, error); dead space; content that tells the user nothing. List findings ordered by impact with a concrete fix each; fix them before the UX check. Findings that change scope or the approved design → report, do not change.
- UX check — every visible UI change, before the PR: layout-grid `check_layout.py` on the changed screens at 375,768,1200 (overflow, off-scale spacing, crooked edges, uneven card heights, targets < 44px) plus impeccable `audit` for accessibility (contrast < 4.5:1, icon-only control without label, no visible focus). All of those = High: fix before merge. Everything else = Medium/Low in the report. Findings never widen scope or override the approved mockup; such a finding → report it, do not change it.
- UX check fallback (skill not available): verify by DOM/Playwright the same High list (contrast 4.5:1 text / 3:1 large text and UI parts, touch targets ≥ 44×44px with ≥ 8px spacing, labels on icon-only controls and inputs, visible focus, no horizontal scroll at 375px, body text ≥ 16px, errors next to their field, loading feedback on async actions, reduced-motion respected, no emoji as icons) and report which skill was not available.
