# Studying a reference

1. Run `tools/.venv/bin/pastiche study <url|file> --slug <short-name> --genre <vox-explainer|lifestyle|film|documentary|music-video|commercial|other>`.
   - A URL is fetched with yt-dlp into `media/refs/<genre>/` (gitignored) and logged in `source.json` so it can be re-fetched.
   - Screen recordings: crop away player chrome first if needed (`ffmpeg -vf crop=...`), otherwise the UI pollutes the palette.
   - Speech is transcribed with mlx-whisper (word timings in `media/derived/transcripts/`, local only).
2. Look at ONE image: `style/references/<slug>/contact.jpg`. Open single frames in `frames/` only to inspect a detail.
3. Fill in **Eye notes** in `analysis.md` (the template is there). Be concrete: name fonts if you can, give
   transition durations in frames, describe how type enters and exits, the grain and texture, the sound.
   "Steal this" = 3 moves, each specific enough to rebuild.
4. Run `pastiche genome`: it updates INDEX.md, genome.json and the numbers block in STYLEBOOK.md.
5. Promote into `STYLEBOOK.md` prose only what is (a) new and (b) likely to recur. Keep the stylebook under 260 lines:
   merge, don't append.
6. Log a diary line: `pastiche diary "studied <slug>" "<1–3 lines: what we learned>"`.

Reading the numbers
- ASL = average shot length. Under 1.5 s is fast; 2–4 s is explainer-normal; over 6 s is contemplative.
- `cuts_on_onset_ratio` vs `chance_ratio`: if the ratio is at least 2x chance, the editor deliberately cuts on hits.
- `asl_by_third`: an open faster than the middle means a hook-heavy structure.
- Grade `split_tone` r-b > 0 = warm, < 0 = cool, per tonal range. Teal/orange = shadows < 0 and highlights > 0.
- `crushed_blacks` near 0 with low contrast = milky/lifted blacks (the Gawx signature).
