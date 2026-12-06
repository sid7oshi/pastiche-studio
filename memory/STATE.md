# STATE (rewritten by /wrap; ≤60 lines)
_Last updated: 2026-12-06 · session 002 (KNOCK-ON EP01)_

## Where we are
- **Project: KNOCK-ON** (Gato's series: weird cause→effect chains, real facts). Code + brief in `Knock On/` (Remotion 4, React).
  EP01 "Did ChatGPT make your phone costlier?" **v2 rendered**: `Knock On/out/knockon_ep01_v2.mp4` (50.0 s, −14.5 LUFS,
  720p preview sent). Waiting on Gato's verdict.
- v2 look: Vox grammar × mascot host × domino-chain spine. 30 fps posterized to 15, 3-sample blur, line boil, paper/grain.
  Everything on a 3:4 stage (y 240–1680) over the full-9:16 blueprint; host stands on the bottom edge.
- VO: ElevenLabs "Hartley" (eleven_v4, audio-tag direction), **take B** chosen by Gato. Captions = ElevenLabs alignment.
- Measured v2 vs v1: ASL 4.6 s (4.1), cuts-on-hits ratio 0.27 (0.14), 153 wpm, −14.5 LUFS.
- Toolkit: 51 tests pass. Uncommitted tool work from earlier (clone/, copylook, editlog, gemini, sfxlib) went in this wrap.

## Next 3
1. Gato reviews v2 → `/critique` with his notes; log verdicts in memory/feedback.md.
2. Host rig: get hi-res pieces from Gemini AI Studio per `Knock On/CHARACTER_GUIDE.md` (poses, mouthless head);
   switch lip-sync to Rhubarb phonemes once pieces land.
3. EP02 "Did GTA 6 cause a $1 billion sick day?": find the series PDF (episode list), research + source table, `/brief`.

## Open decisions for Gato
- **ElevenLabs is free tier = non-commercial + attribution.** Paid plan before any monetised upload (regen VO, same script).
- **Host reads as John Lennon** (round glasses, mop-top, turtleneck): change 2 traits before monetising (guide has options).
- Series PDF never found; the next-chain teaser (GTA 6) is from the pilot. Confirm the episode order.

## Rebuild a VO (any new take)
`python3 vo/el_words.py <alignment.json>` → `../tools/.venv/bin/python vo/envelope.py` → `python3 vo/check_anchors.py` (misses: 0)
→ `npx remotion render src/index.ts KnockOnEp01 out/x.mp4 --concurrency=6 --crf=16` → loudnorm −14.

## Watch out
- Assignment footage + .prproj in ~/Desktop/claude editor/{raw, action sequence exercise } is Gato's: never modify it.
- AE MCP needs AE open + scripting permission; Premiere needs the MCP Bridge panel. Magnific free TTS/music caps hit daily.
