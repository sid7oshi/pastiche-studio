# STATE (rewritten by /wrap; ≤60 lines)
_Last updated: 2026-12-07 · session 003 (KNOCK-ON EP02 GTA built; sources rule)_

## Where we are
- **Project: KNOCK-ON** (Gato's series: weird cause→effect chains, real facts). Code + brief in `Knock On/` (Remotion 4, React).
  EP01 "Did ChatGPT make your phone costlier?" **v2 rendered**: `Knock On/out/knockon_ep01_v2.mp4` (50.0 s, −14.5 LUFS,
  720p preview sent). Waiting on Gato's verdict.
- v2 look: Vox grammar × mascot host × domino-chain spine. 30 fps posterized to 15, 3-sample blur, line boil, paper/grain.
  Everything on a 3:4 stage (y 240–1680) over the full-9:16 blueprint; host stands on the bottom edge.
- VO: ElevenLabs "Hartley" (eleven_v4, audio-tag direction), **take B** chosen by Gato. Captions = ElevenLabs alignment.
- Measured v2 vs v1: ASL 4.6 s (4.1), cuts on hits 0.80 vs 0.27 chance (v1 0.09 vs 0.14), 153 wpm, −14.5 LUFS.
- **Current project: KNOCK-ON EP02 "Did GTA 6 cause a $1 billion sick day?"** (GTA back on, 2026-12-07). Hartley take B,
  `Knock On/src/ep02/` (KnockOnEp02), render `Knock On/out/knockon_ep02_v1.mp4`; sources + YT/IG captions in
  `projects/knockon-ep02/description.md`. Verdict MOSTLY FALSE (ours; PolitiFact wrote an explainer, not a rating).
  Shared rig now generic: `HostRig`, `CaptionTrack`/`buildChunks`, `TrackerRow`; el_words/envelope/check_anchors take paths.
- **EP03 = astrology wedding** (script v2 approved): `projects/knockon-ep03-astrology/`, to build as `src/ep03/`.
- **Rule (professor, 2026-12-07):** every render ships with description.md (YT + IG caption, numbered sources, credits).
- EP02 v1 measured: ASL 3.8 s (12 cuts), cuts on hits 0.50 vs 0.18 chance, 156 wpm, −14.3 LUFS / TP −1.1. 720p preview sent.

## Next 3
1. Gato reviews EP02 v1 (and EP01 v2) → `/critique`; log verdicts in memory/feedback.md.
2. EP03 astrology: 2 Hartley takes → el_words number rules (4.3, 48, 34%, 85.1/63.6, 1989) → PD/CC photos → `src/ep03/`.
3. Host rig: hi-res Gemini pieces per `Knock On/CHARACTER_GUIDE.md`; Rhubarb lip-sync once they land.

## Open decisions for Gato
- **ElevenLabs is free tier = non-commercial + attribution.** Paid plan before any monetised upload (regen VO, same script).
- **Host reads as John Lennon** (round glasses, mop-top, turtleneck): change 2 traits before monetising (guide has options).
- GTA trailer inserts (~4.5 s, muted) may draw Content ID; key-art-only fallback if claimed.

## Rebuild a VO (any new take)
`python3 vo/el_words.py <align.json> <out>` → `../tools/.venv/bin/python vo/envelope.py <wav> <words> <outdir>` →
`python3 vo/check_anchors.py <srcdir>` (misses: 0) → `npx remotion render src/index.ts KnockOnEp0N out/x.mp4 --concurrency=6 --crf=16` → loudnorm −14.

## Watch out
- Assignment footage + .prproj in ~/Desktop/claude editor/{raw, action sequence exercise } is Gato's: never modify it.
- AE MCP needs AE open + scripting permission; Premiere needs the MCP Bridge panel. Magnific free TTS/music caps hit daily.
