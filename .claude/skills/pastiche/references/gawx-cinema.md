# Film / cinematography: the Gawx-inflected look

Sources (verified): Gawx Art is a Mexican filmmaker and illustrator who turned art tutorials into cinematic stories. Signatures:
a constantly moving camera, whip-pans, fast cuts, film grain, and a grade that removes pure blacks and whites ("milky"),
haze and fog for depth and light rays, and heavy sound design. Ground truth comes from studied references: add Gawx videos
with `/study <url> --genre film`. These notes are a starting hypothesis; the genome numbers win.

## Grade recipe (measured on 4 Gawx films, 2026-12-06; see style/references/gawx-*)
The "milky blacks" in blog posts describe his older work. His current work measures as: low-key (luma 0.16–0.26),
deep shadows (16–17% near-black), highlights NEVER clipped (≤0.2%), contrast soft (std 0.14–0.17).
1. Normalise (log → Rec709, or exposure/WB on a grey card).
2. Tone curve: let the shadows sit deep (don't lift the toe). Roll highlights off from ~85% so nothing passes ~95%.
   Lower midtone contrast a touch: the softness lives in the highlight roll-off.
3. Colour: two registers.
   - *YouTube/essay*: warm (warmth +0.06…+0.15, mids r-b up to +0.29), saturation ~0.35–0.5.
   - *Cinema*: neutral white balance, muted saturation ~0.3, desaturated greens.
   Motivated colour comes from *light* (a red room, blue night) and props, not from a global tint.
4. Texture: fine grain, strong natural or added vignette, halation on practicals. Chromatic fringe only at the edges (fisheye shots).
5. Atmosphere: haze for god rays through windows (practical first).
Check: `pastiche look <render>` → crushed_blacks 0.10–0.18, clipped_whites < 0.005, luma 0.16–0.26.

## Camera and cut grammar
- Whip transitions: end shot A on a whip in direction D, start B mid-whip in the same direction, cut on the
  motion-blur peak (1–2 frames of directional blur 40–60 px). Add a whoosh 2–4 frames before the cut.
- Build/hold rhythm: 4–8 fast cuts (≤ 0.6 s) → one long hold (≥ 3 s). Measure with pacing_curve.
- Never fully static: if a locked-off shot is used, add a 1–2% slow push in post.

## Blender (for impossible shots)
Set extensions, fog volumes, god rays, 3D titles that live in the scene. See `blender.md`.
