# LEARNINGS: tool gotchas (grep this, don't cat it). One line each, grouped by tool. Newest last within a group.

## machine
- Shell is zsh: unquoted `$var` is NOT word-split (`set -- $spec` gives one arg). Use a function with explicit args or `${=spec}`.
- zsh: `"$X:l..."` applies the :l (lowercase) modifier and eats the `l`. Brace it: `${X}:linear=true`. ffmpeg here has no drawtext.
- M2 Pro, macOS, Homebrew at /opt/homebrew. Plain `node` on PATH is v20 (~/.zshrc puts node@20 first); Node 26 = /opt/homebrew/bin/node. AE MCP needs Node ≥24.
- The home directory (~) is itself a git repo ("first commit", 2024). This project has its OWN repo; never run git commands from ~.
- Python toolkit runs on uv-managed CPython 3.12 in tools/.venv (system python3 is 3.15, too new for some wheels).
- macOS has no `timeout`; this Homebrew ffmpeg has no `drawtext` (build contact sheets without labels).

## premiere
- Premiere Pro 2027 (CEP runtime CSXS.12). Panel "MCP Bridge (CEP)" installed at ~/Library/Application Support/Adobe/CEP/extensions/MCPBridgeCEP; PlayerDebugMode set for CSXS 9–15.
- Bridge temp dir /tmp/premiere-mcp-bridge must match PREMIERE_TEMP_DIR. The panel is patched (v1) to auto-start the bridge on load.
- Panels are scanned only at launch: after installing or changing the panel, fully quit Premiere (Cmd+Q) and relaunch.
- Premiere truncates source in/out given in float seconds → 1-frame gaps. Always pass (frame + 0.25)/fps. pr_build.mjs does this.
- add_to_timeline_batch with linkAudio:false deletes an A-track clip of the SAME media starting on the SAME frame. Lay silent upper tracks BEFORE V1 dialogue.
- speed_change / set_clip_speed_qe fail ("Illegal Parameter type") on recent builds. Slow-mo = ffmpeg minterpolate into media/derived/, then import.
- add_transition_to_clip "Dip to Black" at the end works and verifies.
- Mixed-resolution clips sit unscaled in the sequence (crop). Set the sequence to the delivery size and scale explicitly.
- Imported items get ids like 000f4242; list_project_items maps names → ids for the EDL "sources" block.
- An unsaved import is lost on a relaunch. save_project after imports.

## after-effects
- AE 2027 installed. The AE MCP (v0.3.2) only auto-finds 2024–2026 → AE_MCP_EXE points at the 2027 .app (set in MCP config + scripts/setup.sh).
- Needs AE Preferences > Scripting & Expressions > "Allow Scripts to Write Files and Access Network" ON, plus macOS Automation permission for the terminal/Claude app.
- A modal dialog (missing footage, crash recovery) blocks every script: instance.dialogs / instance.dismiss_dialog. Open projects via project.open to suppress the missing-files dialog.
- Arbitrary ExtendScript (AE_MCP_ENABLE_EVAL) is OFF on purpose. Ask Gato before enabling it.
- Every MCP call is one undo group. Back up (catalog → backup op) before big changes.

## blender
- Blender 5.3. Addon "MCP for Blender" installed + enabled persistently (blender_mcp.py in ~/Library/Application Support/Blender/5.3/scripts/addons). Server auto-starts when Blender opens.
- Cycles/Metal crashes when big objects or volumes change visibility mid-run with persistent data: render in chunks, shrink instead of hide. One render at a time.
- Auto weights fail on scans: weight by smoothing over the surface. More craft in `blender/`.
- MCP server started with DISABLE_TELEMETRY=true.

## analysis (pastiche study)
- ffmpeg scdet misses colour-only cuts (equal luma, e.g. red→blue graphics). We use our own RGB + histogram detector.
- 60 fps captures of 24/30 fps content duplicate every other frame. The cut gate uses the local 75th percentile (not the median) to avoid false cuts.
- Screen recordings often carry no system audio (refs came in at -42 to -48 LUFS). Use --capture screen|phone so audio stays out of the genome.
- Phone-filmed screens / letterboxed captures: measure a full frame, then --crop W:H:X:Y (lifestyle-fastpaced-01 = 718:400:52:455, film-01 = 826:528:0:68).
- Continuous animation (Vox map oners) has few cuts → contact sheets are topped up with time-based frames (min 18).
- First mlx-whisper run downloads whisper-large-v3-turbo (~1.6 GB, ~6 min) into ~/.cache/huggingface.
- Hype/strobe edits: measured cuts/min counts flash frames. Read "idea rate" off the contact sheet separately.

- `audio.cut_alignment`: the score is `cuts_on_onset_ratio`; `chance_ratio` is the random baseline. Report both, never chance alone.
- vox-explainer genome now counts our own KNOCK-ON renders (3 of 5 refs): cite clean refs (vox-01/02) for targets.
- R128 momentary (400 ms) smears a hit that lands just before a word into the voiced window: judge SFX masking on 100 ms frames.
## remotion (Knock On)
- Symlinked FILES in public/ pointing outside the project 404 in renders (fonts from /System): copy them. Symlinked media DIRS (public/wv → media/) work.
- `interpolate` keyframes must be strictly increasing: clamp in/out ramps to the overlay length (WV kit `useInOut`) or short overlays crash the render.
- Volume > 100 crash = a gain computed from a −120 LUFS reading: files shorter than 400 ms have no momentary loudness; normalise SFX by peak (volumedetect).
- Use Node 24 (`export PATH=/opt/homebrew/bin:$PATH`). First headless launch can hang on "Waiting for root component" behind a macOS pop-up; it clears on retry.
- Motion blur = N full `<Frame>` samples at opacity 1/(j+1), clamped to the last hard cut. Draw captions/kickers OUTSIDE the samples or they ghost.
- Numbers under blur smear: snap the counter's time to the held drawing (`snap()` must match POSTER/FPS: 15 dps → `round((t+1/60)*15)/15`).
- Highlighter: reveal with clip-path inset, never opacity/scaleX ramps (half-transparent strokes read as "half done").
- d3-geo needs clockwise outer rings; pyshp's `__geo_interface__` can hand back CCW → fill covers the globe. Rewind if geoArea > 2π.
- Caption key-word regexes match `bare()` text (all `.,?!:…` stripped): write `15 million`, `\$379 billion`, not `1.5`/`3.79`.
- Bundle once, then `remotion still <bundle> <Comp> --frame=N --scale=0.25` for QA sheets (scale must give integer dims: 0.25/0.5 ok, 0.33 and 0.6667 fail; for a 720p preview render full-res and downscale in ffmpeg); re-bundle after every code edit.
- A scene boundary that lands before a late beat (circle, note) silently cuts it: check the beat's t0 < next S.* boundary.
- Real-photo cut-outs: `Knock On/tools/cutout.swift` (Apple Vision foreground mask, on-device) → RGBA PNG. If it matches the backdrop's colour, hang it OVER the photo frame with a white drop-shadow outline.
- Mix = `src/mix.tsx` + `src/duck.ts` (tests: `npm run test:mix`); levels from `npm run levels` → `src/audio_levels.json`; QA `python3 vo/check_mix.py <bundle> <Comp> src/epNN/envelope.json`; prop `{"stem":"vo|bed|sfx"}` renders one stem.
## voice (ElevenLabs MCP)
- `creative_generate_speech` defaults to generations_count 2: ALWAYS pass 1 (Gato pays). MCP launch discount bills ~0.5 credit/char.
- v4 tags ([softly], [wry], [pause]) + one CAPS word give emotion without being read aloud (WER check via mlx-whisper: 0.03, all number formatting).
- `creative_generate_speech` (eleven_v4) returns per-word alignment in `creative_get_flow_run_status` → skip whisper; drop `[tags]` and dashes.
- Free tier: 10k chars/month (868 chars per 47 s take), non-commercial + attribution. Wikimedia thumbs: request standard widths (1280px), odd widths 4xx.
- loudnorm linear to TP −1 can land at −0.8 after AAC: target TP −1.4 / I −14.2 and re-measure with ebur128.

## topics (pastiche topics)
- ANI RSS returns 403 to scripts: fall back to Google News RSS `site:aninews.in` per section; Google 429s bursts → 1.5 s pause + backoff (`MIRROR_PAUSE`, 0 in tests).
- ANI has no public API, only RSS (403 to scripts, still true 2026-12-24). `pastiche ani` = Google News `site:aninews.in`; drop titles ≤3 words (tag pages).
- last30days: the uv Python has no CA bundle, so every source fails TLS yet it exits 0 with 0 results. `scripts/research.sh` sets SSL_CERT_FILE; read "Partial Coverage", not the exit code.
- last30days would download + run a native binary and check the Keychain on first run: wrapper pins LAST30DAYS_ENGINE=python, LAST30DAYS_SKIP_KEYCHAIN=1. Keyless Reddit is blocked from here; YouTube + HN work.
- Dedupe only within a feed family, or the ANI and HN copies of one story merge and lose the cross-source boost.
## video essays
- yt-dlp 403s on some results: `ytsearch10:` + `-i --max-downloads 1` skips blocked ones. YouTube uploads often pillarbox 4:3 inside 16:9 with a TV vignette: cropdetect needs reset=1 and still misses vignettes, so eyeball one frame and override `crop` in meta.
- No drawtext in this ffmpeg (no freetype): contact sheets are untimed tiles, cell i = start + i*interval.
## swift / vision
- CLT swiftc fails "redefinition of module SwiftBridging": compile with `-vfsoverlay` mapping CommandLineTools/usr/include/swift/bridging.modulemap → empty file. Apple Vision person/instance mattes = no model download (projects/flame-coaches-hype/scripts/vmatte.swift).
- Picking one person from Vision instances: torso (below centroid) median luma + HSV sat separates a navy suit (L 0.15–0.2, S 0.6) from grey polos (L 0.3+, S 0.4); add a <300 px continuity gate or it jumps to edge people.
## machine (render)
- 16 GB RAM: 5 parallel 4K decode workers w/ 60-frame caches → swap + load 500. Use ≤3 workers, cache ≤16 4K frames, cv2.setNumThreads(2–3), ffmpeg -threads 2.
- Files on ~/Desktop can throw "Interrupted system call" under heavy load: retry the read.
