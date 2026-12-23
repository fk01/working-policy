# Install / upgrade the Working Policy (agent instructions)

Tier S policy change. Do these steps, nothing else, no questions:

1. From the target repo root, as one command:
   `d=$(mktemp -d) && git clone --depth 1 https://github.com/fk01/working-policy.git "$d/wp" && python3 "$d/wp/install.py"`
   If the clone is refused, attach the repo with the session's add_repo tool (owner fk01, repo working-policy, read) and retry, or put `gh repo clone fk01/working-policy "$d/wp" -- --depth 1` in place of the `git clone` part of the same command. Leave the temp folder; `rm -rf` is denied by the policy's own settings.
   Read the output: it prints the previous and the new policy version. The script replaces only the marked policy block in CLAUDE.md (Project facts and Project notes are kept), replaces docs/WORKFLOW*.md, .claude/agents/reviewer.md (its `model:` line is kept) and design/base.DESIGN.md, and merges .claude/settings.json without duplicates. It makes no git changes.
2. If it printed a TODO: fill the Project facts from the repo (Tests command; Preview platform: wrangler → Cloudflare Workers, railway.json → Railway, else unknown; Mockup artifact URL or "(none yet)"; Test site and its form: decide them from the repo per docs/WORKFLOW-RELEASE.md — cannot tell whether other people use the app → write "undecided" and put that one question in the Completion Report). If this repo's test/typecheck/lint/build commands are not `npm …`, add the real ones to `allow` in .claude/settings.json.
3. `git status` shows no change → report "already up to date (version X)" and stop. Otherwise: branch `chore/working-policy-<new version>` → commit → push → open a PR whose description is the CHANGES.md entries from the previous version (exclusive) to the new one → merge per core §6 → verify.
4. Completion Report ≤ 3 lines, plus one line: whether main already has branch protection (`gh api repos/{owner}/{repo}/branches/main/protection`; 200 = yes). If not, say so — the user enables it once (block force pushes and deletions, require a PR).
