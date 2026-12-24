---
description: Pastiche, run the YouTube side of an episode (script, package, retention, comments, plan, audit)
argument-hint: <script|package|shorts|retention|viral|comments|plan|audit|seo> <episode / link / pasted text>
---
Use the `pastiche` skill. YouTube job: $ARGUMENTS

1. Read `.claude/skills/pastiche/references/social.md` and `style/VOICE.md`. Open ONE `yt-*` skill from the table; house overrides win.
2. Run that skill's Python tool on the real text and show the numbers. Don't eyeball hooks, titles or retention.
3. `package` writes into `projects/<p>/description.md`: titles, thumbnail brief, description with numbered sources, pinned comment, credits.
4. Recommend one option and say why. Never publish, reply or log in: end with the block Gato pastes.
