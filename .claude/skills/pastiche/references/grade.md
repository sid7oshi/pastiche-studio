# Colour

Start from the brief's look tags and the target genome numbers (luma, contrast, saturation, warmth, split_tone).
1. Grab a frame of the current cut: Premiere `export_frame` or AE `ae_render_frame` → `media/derived/`.
2. Measure it: `tools/.venv/bin/pastiche look <file.mp4>` (or on a short render). Compare with the target numbers.
3. Adjust in-app (Premiere `color_correct` / `apply_lut`, AE Lumetri via `ae_do`), re-measure, and stop at the target ±10%.
4. LUTs live in `assets/luts/` (small, committed) and get logged in `assets/REGISTRY.md`.
Skin tones stay on the skin line no matter the look. Check a face before you call a grade done.
Recipes: `gawx-cinema.md` (milky film look). Vox explainers are graphic: grade the footage inserts toward the piece's palette.
