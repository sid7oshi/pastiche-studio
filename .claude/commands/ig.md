---
description: Pastiche, run the Instagram side of an episode (reel, caption, carousel, story, replies, plan, audit)
argument-hint: <reel|caption|package|carousel|story|replies|comments|viral|plan|profile|audit> <episode / pasted text / screenshot>
---
Use the `pastiche` skill. Instagram job: $ARGUMENTS

1. Read `.claude/skills/pastiche/references/social.md` and `style/VOICE.md`. Open ONE `ig-*` skill from the table; house overrides win.
2. Run its tool (`hookscore.py`, `beats.py`, `caption.py`, `detect.py`) and show the result. ONE ASK warnings are ignored on purpose: we don't do CTAs.
3. `package` writes the caption (5 hashtags max, sources kept) into `projects/<p>/description.md` next to the YouTube block.
4. Recommend one option and say why. Never post, comment, DM or log in: end with the block Gato pastes.
