# FLAME Sports: COACHES (hype sequence)
**Deliverables:** 20.0 s hype sequence · 16:9 · 1920×1080 preview (4K master later) · 30 fps · original synthesized score
+ `description.md` (credits; no on-screen facts, so no sources list beyond footage/music credits)
**Source footage:** ONLY `~/Downloads/dji_sportsatflame/Coach_seq.mp4` (Gato's rule, 2026-12-07: every other file in that folder is out of bounds;
`reference effects/` is study-only). 3 shots inside it: drone 0–48.18 s · ground pull-back 48.18–69.30 s · sideways track 69.30–87.65 s.
**One-line idea:** the coaching staff walk out of the dark like a team, and one man stands at the centre of it all: the Head of Sports.

## Pastiche formula
Ref "fast motion background" (Pr tut)'s **masked hero over strobing, colour-washed plates** ×
Ref "wipe transition" (Pr tut)'s **B&W spotlight hold + rotational whip** ×
Ref "smooth flow" (Pr tut)'s **horizontal streak whip + mono flicker** ×
our signature (posterize time at 15 dps on 30, jitter as seasoning: feedback 2026-12-06)

## Targets
| metric | target | from |
|---|---|---|
| idea rate | a new visual idea every 0.4–0.8 s | STYLEBOOK hype playbook |
| hard shot changes | 4 (drone → B → C + holds) inside 20 s, every one on a downbeat | doctrine §5 |
| tempo | 150 BPM: beat = 0.4 s = 12 frames; bar = 48 frames | chosen so frame maths stays exact |
| look | steel-night: crushed navy blacks, neutral-cool highs, greens pulled to teal, sat 0.85, grain 4 % | STYLEBOOK through-line 1 + 5 |
| one loud thing per shot | hyperzoom / B&W hold / speed-up / fast-bg / posterize / aura: never two at once | ART-DIRECTION §1.3 |
| silence | 1 held breath: the freeze at 3.2–4.4 s | ART-DIRECTION §1.6 |
| loudness | −14 LUFS, TP ≤ −1.0 | platform |
| cuts on hits | ≥ 2× chance | doctrine §5 |

## Beat sheet (frame @30 fps · time · source)
| frames | time | device | source |
|---|---|---|---|
| 0–96 | 0.0–3.2 | **HYPERZOOM**: drone push sped 3×→7× + digital zoom 1→2.4 onto the man on the halfway line, last 10 f punch to 6× with true zoom motion blur | drone 0→14.6 s |
| 96–144 | 3.2–4.8 | **FRAME HOLD #1**: freeze, 2-frame white flash, B&W crush, spotlight iris on him (ref 3), slow push 1.00→1.06, heartbeat; last beat reversed whoosh | drone 14.6 s |
| 144–216 | 4.8–7.2 | **OPTICAL-FLOW SPEED-UP**: staff file out + fan into arc at ~10×, 180° synthetic shutter (flow-filled sub-frames) so it smears, never strobes; ease-out with flow slow-mo into… | drone 15→46.4 s |
| 216–240 | 7.2–8.0 | **FRAME HOLD #2**: arc complete, hyperzoom snap 1→1.6 into the centre, ultramarine wash flash | drone 46.4 s |
| 240–336 | 8.0–11.2 | **FAST-MOTION BACKGROUND**: line of coaches matted (Apple Vision), sky replaced by plates cycling every 2 f; plates = drone frames in mono washes + halftone/scanline/grain/RGB-split texture; bigger shift on every snare | pull-back 48.3→54.0 s |
| 336–432 | 11.2–14.4 | **POSTERIZE TIME** 15 dps + 1-step ghost lag (25 %), horizontal streak whip in, punch 1.00→1.08 on snares | track 69.4→75.6 s |
| 432–528 | 14.4–17.6 | **AURA: "COLD CROWN"** on the Head of Sports (see below); posterize continues; freeze 18 f when he is dead centre | track 76.4→79.2 s |
| 528–600 | 17.6–20.0 | posterized closing pass, final freeze + flash at 19.2 s, cut to black at 20.0 | track 81.2→87.4 s |

## Aura art direction: "COLD CROWN"
He is the still centre of the storm. Authority = restraint: no sparks, no lightning, no lens flares, no anime fire.
- **World**: everything except him drops to 25 % saturation and −0.35 stop over 6 frames. He keeps full colour.
- **Rim** (layer 1): 3 px hard edge hugging his matte, `#E6F4FF` ice-white, alpha 0.9.
- **Corona** (layer 2): 20–70 px glow, gradient `#7FB2FF` (inner) → `#2B5BFF` (outer) electric ultramarine, alpha 0.7.
  Displaced upward by animated fBm noise drifting 0.5 frame-heights/s so it licks like cold flame or heat, not a sticker outline.
- **Haze** (layer 3): 180 px navy bloom `#1A2A6B`, alpha 0.3, so the glow lights the air around him.
- **Breath**: +25 % intensity on every kick, decays over 8 frames. Aura rides the posterize steps (it stutters with him).
- Grain sits on top of everything (texture is honesty).
- Colour logic: the footage already has blue LED rims, so the aura is the same family pushed to full saturation, the only saturated thing on screen.

## Score (original, synthesized in numpy: no licence risk)
150 BPM D minor drill/trap. Intro riser + accelerating ticks (0–3.2) → BOOM + silence/heartbeat (3.2–4.4) → reversed whoosh → DROP at 4.8 (808 slides,
clap on 2 & 4, hat rolls) → whip SFX on each transition → aura bars thin to 808 + sub-choir drone → final boom 19.2 → tail.
Mixkit hits/whooshes (client-safe, registered) layered on transitions.

## Risks & licences
- Footage: FLAME's own (Gato). People are FLAME staff: fine for internal/college use.
- Music: original, synthesized here. Mixkit SFX: Mixkit free licence.
