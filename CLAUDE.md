# working-policy — maintainer notes

This repo is the single source of the Working Policy that gets installed into fk01's other repos. It is not itself governed by that policy.

- Reply in Thai; English for technical terms. Keep replies short.
- The policy lives in `files/`. Never edit a copy inside another repo; change it here, then the user reinstalls there with the one-line command in README.md.
- Every change to `files/`:
  1. Bump `Policy version: X (YYYY-MM-DD)` in `files/CLAUDE.policy-block.md` and the titles of `files/docs/WORKFLOW*.md` to the same version. x.y for rule changes, x.y.z for wording or tooling fixes. After x.9 comes (x+1).0, never x.10: installed copies may read 3.10 as older than 3.9.
  2. Add a `CHANGES.md` entry at the top listing each rule changed, one line each.
  3. Check `install.py` still works: in a scratch git repo run `python3 -I <this repo>/install.py` and confirm it exits 0.
  4. Commit directly to main with the version in the message. No PR, no review, no gates in this repo.
- Keep `files/CLAUDE.policy-block.md` wrapped in the BEGIN/END markers and under ~65 lines; detail goes to `files/docs/WORKFLOW.md`, or to `WORKFLOW-UI.md` / `WORKFLOW-RELEASE.md` when only some tasks need it.
- Never add a `model` field to `files/.claude/agents/reviewer.md`; models follow the app's settings.
