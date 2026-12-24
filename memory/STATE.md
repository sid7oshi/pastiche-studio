# STATE (rewritten by /wrap; ≤60 lines)
_Last updated: 2026-12-24 · v0.2: YouTube + Instagram desks, last30days research, ANI search, audience loop (session 005 = WandaVision essay)_

## Where we are
- **v0.2 (Gato, 24 Dec): Pastiche is now a taste-based editor that learns from him AND runs YT/IG for faceless media.** `/research` `/yt` `/ig` `/learn`,
  playbook `references/social.md`, voice `style/VOICE.md` (handles still TODO), `pastiche ani|audience`. Never posts; he does.
- **NEW: WandaVision essay "Stay Tuned"** (Screen Studies final, brief PDF in ~/Desktop/Sem 5 FLAME/Video Essay Screen Studies/).
  2 parts, 4:3 1440×1080, Apple type, Gato's voice clone (one take each), P1 4:23 + P2 4:43 = 9:06. Bible: `projects/wandavision-essay/BIBLE.md`,
  plans `scripts/plan_p1.py|plan_p2.py` → `build.py` → `Knock On/src/wv/p1|p2.json` (Remotion comps WV01/WV02, kit `src/wv/kit.tsx`).
  Master: `bash projects/wandavision-essay/scripts/master.sh both` → `Knock On/out/stay_tuned_{part1,part2,full_essay}.mp4`. Coursework only.
- **Pastiche → a media house, one step at a time** (README roadmap). KNOCK-ON is Gato's lab for audience, editing and taste.
- **Project: KNOCK-ON** (weird cause→effect chains, real facts). Code in `Knock On/` (Remotion 4). Shared rig: `HostRig`,
  `CaptionTrack`/`buildChunks`, `ui.tsx` (Paper/Source/Credit/Draw/Domino), `lib.ts`; new: `src/mix.tsx` + `src/duck.ts` (envelope duck).
- EP01 v2 and EP02 v1 delivered (EP02 1080p polished master done). Gato: "good job on the video keep it up".
- **Current: EP03 "Half of India is cursed. By maths."** (Manglik taboo; verdict "Mars can't ruin a marriage. It can still cancel one.")
  `Knock On/src/ep03/` (KnockOnEp03), 48 s, Hartley take A. Direction (Gato 8 Dec): softer hook, ~1.5 s MMH flow, host only for
  verdict + outro, court beat as a REC/HUD case file. Retro = seasoning only (CRT on screens, grain 0.3, light shake).
  v1 → Gato: "looks perfect" except the drawn garland → **v2 swaps in a real CC0 garland cut-out** (`tools/cutout.swift`, Apple Vision).
  Renders: `Knock On/out/knockon_ep03_v2_preview720.mp4`, `knockon_ep03_v2_1080p.mp4` (v1 files kept for comparison).
  Script/beats/measurements: `projects/knockon-ep03-astrology/script_v3.md`; captions + 8 sources: `description.md`.
- EP03 measured: ASL 1.23 s, 47.5 cuts/min, cuts-on-onset 1.27× chance (MMH's own 1.2–1.4×), −14.5 LUFS / TP −1.2.
  Mix: bed 22.1 LU under VO (p5 13.5), SFX 8.6 dB under words → PASS. (EP02 was 8.7 / 1.0: the "bg too loud" note.)
- **Topic scout:** `tools/.venv/bin/pastiche topics` (ANI via Google News mirror + Hacker News; scores, dedupes vs
  `projects/_topics/covered.txt`). `/brief` Step 0 runs it and offers the top 3. Last run: `projects/_topics/2026-12-08.md`.
- Laws now: every render ships with description.md · `vo/check_mix.py` PASS before showing a render · real photos for every
  depicted object (props too), drawn only for data/diagrams · no like/subscribe CTAs, end on a question · never stamp a negative
  label on real people or religious imagery.

## Next 3
0. Gato reviews `stay_tuned_full_essay.mp4`; notes → re-run plan_pN.py + master.sh (VO is fixed: never regenerate without asking).
1. Gato signs off EP03 v2 → he uploads (paste `description.md`, pin sources). Add any notes to memory/feedback.md.
2. EP04: run `pastiche topics`, pick from the top 3 with Gato, `/brief` it in the EP03 kit (MMH flow + mix law).
3. Once an episode is live: `/learn <slug> <url>`. The audience loop is built but has 0 posts; it needs 4 per platform to say anything.

## Open decisions for Gato
- **ElevenLabs is free tier = non-commercial + attribution.** Paid plan before any monetised upload (regen VO, same script).
- **Host reads as John Lennon** (round glasses, mop-top, turtleneck): change 2 traits before monetising (CHARACTER_GUIDE options).
- Daily topic scout on a schedule? (not installed; ask before adding anything persistent)
- GTA trailer inserts in EP02 (~4.5 s, muted) may draw Content ID; key-art-only fallback if claimed.

## Rebuild a VO (any new take)
`python3 vo/el_words.py <align.json> <out>` → `../tools/.venv/bin/python vo/envelope.py <wav> <words> <outdir>` →
`python3 vo/check_anchors.py <srcdir>` (misses: 0) → `npm run levels` → bundle → `python3 vo/check_mix.py <bundle> <Comp> <env>` →
render (preview: full-res CRF 16 → ffmpeg 720p; master: CRF 12 PNG bt709 → two-pass loudnorm −14.2/TP −1.4 + h264_metadata).

## Watch out
- Assignment footage + .prproj in ~/Desktop/claude editor/{raw, action sequence exercise } is Gato's: never modify it.
- Parallel sessions share feedback/LEARNINGS/INDEX/STYLEBOOK/genome: if another session is mid-flight, commit only your own hunks
  (HEAD + your edits via `git hash-object -w` / `update-index --cacheinfo`). FLAME COACHES hype v2 is committed (`projects/flame-coaches-hype/`).
- Remotion `--scale` must give integer dims (0.25/0.5). ANI RSS 403s scripts (mirror handles it). Magnific free caps hit daily.
