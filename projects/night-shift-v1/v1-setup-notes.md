# Claude video editor (starter) — setup notes

- Machine: Apple Silicon Mac (arm64), macOS, Homebrew at /opt/homebrew.
- Node: ~/.zshrc puts node@20 first on PATH, so a plain `node` in a fresh shell is v20. Always call Node 22+ by absolute path: /opt/homebrew/bin/node (v26).
- Python for WhisperX: uv finds 3.11 at /Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11.
- Folder layout: raw/ (raw clip), transcript/ (words.json, cuts.json), scripts/, vendor/ (cloned connectors).
- The folder "action sequence exercise " (trailing space in name) was here before setup and was empty.
- Finishing app: Adobe Premiere Pro. Connector: vendor/premiere-mcp at v1.2.3 (12684e3), registered in .mcp.json as "premiere-pro".
- Bridge temp folder: /tmp/premiere-mcp-bridge (panel default; must match PREMIERE_TEMP_DIR). PlayerDebugMode set for CSXS 9–15.
- setup:mac also added a "premiere-pro" entry to ~/Library/Application Support/Claude/claude_desktop_config.json.
- WhisperX venv: ~/.cache/video-editor/whisperx-venv (whisperx 3.8.6, torch 2.8.0, CPython 3.11.5). Mac → CPU int8. Never recreate it.
- Premiere 2026 (26.5.2) and 2027 (27.0) are both installed; both use CEP runtime CSXS.12. User edits in 2026.
- Panels are only scanned when Premiere launches: after installing or changing the panel, Premiere must be fully quit (Cmd+Q) and relaunched.
- Panel patched to auto-start the bridge on load (one line in bridge-cep.js init, marked "auto-start (claude editor)"), in both the clone and the installed copy. Re-running setup:mac copies the patched clone.
- raw/ holds 12 clips of scripted horror-scene raw footage (multi-cam SC01–SC03 plus numbered clips): 1280x674 (one is 1280x720), 23.976 fps (24000/1001), with audio, about 48 min in total. This is not talking-head footage.
- Job changed (user, 2026-11-20): NOT a transcript cut. User wants a paced, story-driven horror edit across all 12 clips ("B-grade film", "manipulate space and time"). No transcription.
- User chose to build inside the already-open Premiere project "Sound and editing activity 1.prproj" (the clips are already in its "Action seq" bin). Make a NEW sequence there; don't touch anything else in it.
- Edit plan: transcript/cuts.json (53 shots, ~2:03, frame-snapped at 24000/1001, out_frame exclusive). Shot notes in transcript/shot_log.md, storyboards in transcript/storyboard/. Clip ids c01–c12 map to files in transcript/sheets/index.tsv.
- Slates say MOS; the camera audio is scratch only. The cut is picture-driven.
- c09 is 1280x720; every other clip is 1280x674. The sequence should be 1280x674 at 23.976.
- Driving Premiere without an MCP restart: scripts/pr.mjs <tool> '<json>' loads the connector's compiled tools and talks over the same /tmp/premiere-mcp-bridge. Works whenever the panel is open.
- After the relaunch, the open project was EMPTY (the 12 clips seen earlier were never saved). They were re-imported into bin "Action seq" (item ids 000f4242–000f424d map to c01–c12).
- Premiere truncates source in/out given in float seconds: some out-points landed one frame short, leaving 1-frame gaps. Fix: pass every time as (frame + 0.25)/fps. scripts/build_premiere.sh does this; verify with scripts/verify_timeline.mjs and scripts/verify_sources.mjs.
- Built 2026-11-20: sequence "NIGHT SHIFT" (id in transcript/sequence_id.txt). 53 clips on V1+A1, 2957 frames, verified frame-exact, no gaps, project saved.
- c09 (1280x720) sits unscaled in the 674-high sequence, so about 23 px is cropped from the top and bottom.
- WhisperX on this Mac needs SSL_CERT_FILE=certifi bundle (python.org Python has no root certs); scripts/transcribe.py sets it.
- v2 (2026-11-20, user rejected v1 as a montage): story edit "NIGHT SHIFT v2" (id in transcript/sequence_id_v2.txt), 1:15, 33 clips.
  Plan: scripts/plan_v2.py -> transcript/edit_v2.json -> scripts/build_v2.mjs (builds + verifies frame-exact) ; preview: scripts/preview_v2.py.
  Structure: cold open dock chase -> kitchen, her CU take (c07 235-276) on V1/A1 as the spine -> flashbacks on V2 (silent) under her VO -> half-speed POV axe -> "I woke up" = c02 gasp -> kitchen -> look over shoulder -> mask, Dip to Black.
- The kitchen scene is scripted as a DREAM ("I just had the weirdest dream ever"). Bedroom c02 = waking from it.
- Every action clip has crew talk (slates, "action", "cut") on its audio: flashbacks must stay silent. c05 60.4-66.5 is speech-free (used for the cold open).
- Connector gotcha: add_to_timeline_batch with linkAudio:false deletes an A-track clip of the SAME media starting on the SAME frame. Lay silent V2 cutaways BEFORE the V1 dialogue.
- speed_change / set_clip_speed_qe fail on Premiere 26.5.2 ("Illegal Parameter type"). Slow motion = render with ffmpeg minterpolate into raw/derived/ and import (s11 = c11 270.0-273.6 s at 50%).
- add_transition_to_clip "Dip to Black" at end works and verifies.
