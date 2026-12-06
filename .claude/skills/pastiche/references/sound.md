# Sound design

- Local library is indexed in `assets/sfx/catalog.tsv`. Search with `tools/.venv/bin/pastiche sfx whoosh` (all words must match).
  Re-index after adding sounds: `pastiche sfx-index`.
- Levels: dialogue/VO -16 to -18 LUFS short-term, music beds -24 to -28 under VO, SFX peaks 6–8 dB under the VO.
  Deliver at -14 LUFS integrated (YouTube/Instagram), true peak ≤ -1 dBTP.
- Every whip gets a whoosh (lead the cut by 2–4 frames). Every type slam gets a hit. Every hold gets room tone, never digital silence.
- Measure the mix: `pastiche study <render>` → audio.loudness + cut_alignment.

## Licences (this will become a company, so get it right now)
| source | licence | client/monetised work? |
|---|---|---|
| BBC Sound Effects / BBC Rewind (sound-effects.bbcrewind.co.uk) | RemArc: personal, educational, research | **NO**. Personal and school projects only |
| Mixkit (via ghost-editor library) | Mixkit free licence | yes, within its terms |
| ~/Desktop/SFX (Gato's existing library) | unknown per file | check the source before client use |
Log anything new in `assets/REGISTRY.md`.
