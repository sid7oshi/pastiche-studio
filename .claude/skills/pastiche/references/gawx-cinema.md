# Film / cinematography: the Gawx-inflected look

Sources (verified): Gawx Art is a Mexican filmmaker and illustrator who turned art tutorials into cinematic stories. Signatures:
a constantly moving camera, whip-pans, fast cuts, film grain, and a grade that removes pure blacks and whites ("milky"),
haze and fog for depth and light rays, and heavy sound design. Ground truth comes from studied references: add Gawx videos
with `/study <url> --genre film`. These notes are a starting hypothesis; the genome numbers win.

## Grade recipe (Lumetri or AE; or Resolve if Gato prefers)
1. Normalise (log → Rec709 LUT, or exposure/WB by eye on a grey).
2. Tone curve: toe lifted so 0 maps to roughly 5–7%; highlights rolled so 100 maps to roughly 92–94%; gentle S in the mids.
3. Colour: hold saturation in the midtones; slightly desaturate the shadows; warm mids, neutral or cool shadows (check split_tone).
4. Texture: grain (35 mm, about 15–20%, size 1.2), halation on highlights (red-orange glow, threshold 85%),
   optional chromatic aberration at the frame edges only (Quick Chromatic Aberration 3 if installed, otherwise channel offset 1–2 px).
5. Atmosphere: practical haze first; digital mist or light-ray overlays from `assets/` second (registry-logged).

## Camera and cut grammar
- Whip transitions: end shot A on a whip in direction D, start B mid-whip in the same direction, cut on the
  motion-blur peak (1–2 frames of directional blur 40–60 px). Add a whoosh 2–4 frames before the cut.
- Build/hold rhythm: 4–8 fast cuts (≤ 0.6 s) → one long hold (≥ 3 s). Measure with pacing_curve.
- Never fully static: if a locked-off shot is used, add a 1–2% slow push in post.

## Blender (for impossible shots)
Set extensions, fog volumes, god rays, 3D titles that live in the scene. See `blender.md`.
