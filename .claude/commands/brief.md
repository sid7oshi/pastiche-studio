---
description: Pastiche, start a video project with a pastiche formula, target numbers and a shot list
argument-hint: <project idea / footage path / deliverable>
---
Use the `pastiche` skill. New project: $ARGUMENTS

Series episode with no topic given? Run `tools/.venv/bin/pastiche topics` first and offer the top 3 (brief.md step 0).
Read `style/STYLEBOOK.md` and `style/genome.json`, then follow `.claude/skills/pastiche/references/brief.md`.
Pick the formula yourself (up to 3 named sources, each with a job) and justify each pick in one line.
If footage is given, probe it (`pastiche cuts` / ffprobe) and build the shot list from what actually exists.
Write `projects/<slug>/brief.md`, update `memory/STATE.md` (current project), and end with the one decision only Gato can make.
