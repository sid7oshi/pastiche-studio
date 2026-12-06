# Explainers: Vox-style motion in After Effects

## The grammar (quote it precisely)
| device | build | timing |
|---|---|---|
| Paper-collage cut-out | photo + mask, 6–10 px white stroke "scissor edge", hard drop shadow (offset 8–14 px, 0% softness, 35% opacity) | in: 8–10 frame scale 96→100 + position nudge, ease-out (60% influence) |
| Document push + highlight | scan or texture, slow push 100→112% over the line; highlighter = shape layer, Trim Paths 0→100 in 6–8 frames, multiply blend | highlight lands ON the stressed word (word timings from transcript) |
| Map zoom | vendor `map-animation` skill (Vox-style) OR AE: borders as shape strokes, Trim Paths draw-on, camera push, pulsing dot (scale 100→160, opacity 100→0, loop 24f) | world→country 36–48 f, hold, country→city 24 f |
| Kinetic headline | big grotesk, tight leading, words in on the VO, 3–4 f stagger | out: hard cut, never fade |
| Parallax 2.5D | 3 depth layers + 1 camera, 3–5% drift over the shot | continuous |
| Texture pass | paper grain overlay (multiply 20–30%), subtle gate weave 0.5 px, film dust | always on |

Palette: one ground (off-white or deep navy), one ink, ONE accent (highlighter yellow) as "look here".
Type: confident grotesk headlines plus serif for quotes. Fonts must be licensed (Adobe Fonts is OK in Gato's CC plan).

## Workflow with the `aftereffects` MCP
1. `ae_context`, then `ae_project_info`. Back up first (`ae_catalog` lists the backup op, then `ae_do` it).
2. Build from the VO: transcribe (`pastiche study <vo.wav> --genre vox-explainer`, or the transcript in `media/derived`),
   mark stressed words, and make a beat table in `projects/<p>/beats.md` (word → frame → device).
3. Make comps through `ae_do` operations (discover them with `ae_catalog`). One comp per beat, then a master comp.
4. Verify: `ae_render_frame` at each beat's key frame, assemble the frames into a contact sheet, compare with the reference contact sheet.
5. Render via aerender (`/Applications/Adobe After Effects 2027/aerender`) or the AE render queue to `media/renders/`.
- Arbitrary ExtendScript is OFF (`AE_MCP_ENABLE_EVAL` unset) on purpose. Ask Gato before enabling it.
- Expressions help: vendor `motion-design-skills/skills/after-effects/SKILL.md`.
- Map / diagram / infographic: open the matching vendor skill (vendor-index.md). Many render in HTML/Remotion,
  so import their MP4/PNG-sequence output into AE for the texture pass, so everything shares one material.
