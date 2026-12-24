---
description: Pastiche, learn from a published post (numbers, retention, comments) or from Gato's verdict
argument-hint: <episode-slug> <link / numbers / screenshot / retention.csv / comments / what you thought>
---
Use the `pastiche` skill. Learn from: $ARGUMENTS

1. Read the Learning section of `.claude/skills/pastiche/references/social.md`.
2. Numbers: `tools/.venv/bin/pastiche audience log <slug> --platform yt --url <url> --theme "<what they argued about>"` (YouTube fills itself in) or
   `--platform ig --views N --shares N --hold3 N ...`. Then `pastiche audience report`. Only log numbers Gato gave you or the tool fetched.
3. Retention CSV: run `yt-retention`'s `retention.py <csv> --duration <seconds> --transcript <srt>` (no duration = no timecodes), and name the one line where people left.
4. Gato's words: append to `memory/feedback.md` (`date · project · his words · the rule it implies`); promote on the third repeat.
5. Reply with: what we learned, what changes next time (one thing), and any place the numbers disagree with his taste.
