---
description: Pastiche, end the session (update STATE, diary, learnings, then commit and push to the public GitHub repo)
argument-hint: [one-line summary]
---
Use the `pastiche` skill. Wrap up this session. $ARGUMENTS

1. Rewrite `memory/STATE.md` (60 lines max): current project(s), what's in flight, next 3 actions, open decisions for Gato.
2. Diary: `tools/.venv/bin/pastiche diary "<title>" "<what we did, what we learned about Gato's taste, what broke>"`.
   Write it like a maker's journal: honest, specific, a little personality. This is the public build log one day.
3. New tool gotchas go in `memory/LEARNINGS.md` (one line each, grouped by tool). Taste notes go in `memory/feedback.md`.
4. `tools/.venv/bin/pastiche budget` must pass. If a file is over budget, compress it (merge, don't delete lessons).
5. `git add -A && git commit -m "<type>: <summary>"` then `git push`. Never commit media or coursework: the repo is public, so read `git status` first (new coursework folders go in `.git/info/exclude`).
Reply with: what was committed, the STATE "next 3", and the budget line.
