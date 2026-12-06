# Cutting in Premiere Pro (2027)

Connection: the `premiere-pro` MCP talks to the **MCP Bridge (CEP)** panel over `/tmp/premiere-mcp-bridge`.
In Premiere: Window > Extensions > MCP Bridge (CEP). The bridge auto-starts. Check with `verify_premiere_connection`.
After a panel install or update, Premiere must be fully quit and relaunched.

## Build an edit from an EDL (preferred over many single MCP calls: fewer tokens, verified)
1. Import media (`import_media` / `import_folder` into a bin). Get project item ids with `list_project_items`.
2. Write `projects/<p>/edl.json`:
```json
{ "name": "SEQ NAME", "fps": "24000/1001",
  "sources": { "c01": "000f4242", "c02": "000f4243" },
  "items": [ { "track": "V1", "clip": "c01", "in": 120, "out": 240, "at": 0, "audio": true, "note": "hook" },
             { "track": "V2", "clip": "c02", "in": 10,  "out": 58,  "at": 60, "audio": false, "note": "cutaway" } ] }
```
   Frames are integers, `out` is exclusive, `at` is the timeline frame.
3. `/opt/homebrew/bin/node scripts/pr_build.mjs projects/<p>/edl.json` builds the sequence, lays upper tracks
   first (silent) and V1 with audio last, then **verifies every clip frame-exact** and saves the project.
4. Preview: `export_sequence` to `media/renders/<p>/`, then `pastiche study` the render and compare with the brief targets.

## Gotchas (full list: memory/LEARNINGS.md)
- Pass times as `(frame + 0.25)/fps`. Premiere truncates float seconds, which leaves 1-frame gaps.
- `add_to_timeline_batch` with `linkAudio:false` can delete an A-track clip of the same media starting on the same frame. Lay silent upper tracks BEFORE V1 dialogue.
- `speed_change` fails on recent builds. For slow motion, render with ffmpeg `minterpolate` into `media/derived/` and import.
- Mixed resolutions: set the sequence to the delivery size and scale clips explicitly.

## Editorial craft checklist
J/L cuts on dialogue · cut on motion (whips are motion-matched across the cut) · no jump without a reason ·
hold one beat longer than comfortable once per piece · first 3 s must show the promise · end on a button, not a fade.
