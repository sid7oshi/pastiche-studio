---
description: Pastiche, build or revise the edit in Premiere Pro from the project brief
argument-hint: <project-slug> [notes]
---
Use the `pastiche` skill. Cut: $ARGUMENTS

Read `projects/<slug>/brief.md` and `.claude/skills/pastiche/references/premiere.md`, and grep `memory/LEARNINGS.md` for premiere.
Plan the edit as `projects/<slug>/edl.json`, build it with `scripts/pr_build.mjs` (verified frame-exact), export a preview to
`media/renders/<slug>/`, run `pastiche study` on the preview (slug `<slug>-vN`), and show Gato a delta table: target vs actual.
Fix anything off by more than 15% before you present it, unless it's a deliberate choice you name.
