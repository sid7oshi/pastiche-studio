# KNOCK-ON · EP 01: "Did ChatGPT make your phone costlier?" (draft v2)

Vertical 1080×1920, 30 fps, animation posterized to 15 fps ("on twos"), 50.0 s. All graphics, sources and captions sit on a
3:4 stage (y 240–1680); the blueprint fills the full 9:16. The host stands on the bottom edge. Series: weird cause→effect chains, real facts.

## Formula
**Vox's explainer grammar × Kurzgesagt-style mascot host × the pilot's domino-chain spine.**
- **Vox** does the grammar: paper cut-outs with hard shadows, B&W halftone b-roll with a credit on the edge, maps that draw on and fly,
  a yellow highlighter as "look here", graphics landing on the stressed word, hard cuts and never dissolves.
- **Mascot host** gives the show a face: he opens, reacts ("Sounds fake?") and delivers the verdict. He's off screen while the evidence plays.
- **Pilot spine:** six dominoes = six proof steps. Each one tips when its step is proven, and the row becomes the top-of-frame tracker.

## Look
- Ground: Gato's blueprint grid. Material: paper texture + grain (overlay 55%) + dust + vignette + 0.7 px gate weave.
- Ink `#141414` · paper `#F2EDE4` · highlighter `#FFE14D` · signal red `#E8372C` (price-up only).
- Type: Anton caps (headlines, map labels, navy sticker stroke) · Prata (numbers) · Inter 800 (kinetic captions: each word blurs/zooms in as it's spoken) · Manrope (sources, credits).
- Motion: 15 fps drawings with per-drawing line boil (±1.4 px, ±0.35°), 3-sample motion blur (180° shutter) that never crosses a hard cut.

## Targets vs. stylebook (vox-explainer)
| | target | v1 |
|---|---|---|
| graphic change | every 1–1.5 s | ~1.2 s (measure with `pastiche study`) |
| VO WPM | 150–170 | ~160 (125 words / 47 s) |
| hard cuts | ~ every 4 s | 8 scene cuts in 49 s (ASL ~5.4 s) |
| loudness | −14 LUFS | normalised at export |

## Script (125 words) and sources
| line | claim | source |
|---|---|---|
| Your next phone will cost more. And part of the reason… is ChatGPT. | hook | (see below) |
| Every AI answer runs in a data centre, packed with memory chips. | AI → memory demand | photo b-roll, credited |
| Nearly nine in ten of those chips come from just three companies. | Samsung 37.8% + SK hynix 28.7% + Micron 20.6% = 87% of DRAM revenue | TrendForce, 1 Dec 2026 (Q3 2026) |
| The same factories make your phone's memory. AI pays more, so they followed the money. | capacity shifts to server/HBM | TrendForce Q3 2026 (cloud orders drove prices); Counterpoint |
| Phone memory got scarce; its price jumped over 50% in three months. | mobile DRAM >50% QoQ, Q1 2026 | Counterpoint Research (via Communications Today) |
| In India, phone prices rose 16% in six months. Budget phones? Up 32. | avg. +16% H1 2026; sub-₹10k ≈ +32% | Counterpoint Research, 29 Sep 2026 |
| Mostly true: the whole AI boom, plus a weaker rupee. | memory costs + weaker rupee | Counterpoint via Economic Times (2026) |

Dropped from the pilot: "budget phone sales almost halved (−47%)". I could not verify it. Counterpoint reports festive sales **−22%** (Digitimes, 27 Nov 2026) if you want a sales stat back in.

## Open items for Gato
1. **Voice licence.** v2 uses ElevenLabs on the free tier (non-commercial). For a new take: `python3 vo/el_words.py <alignment.json>`,
   `../tools/.venv/bin/python vo/envelope.py`, then `python3 vo/check_anchors.py` (must say misses: 0).
2. **Host likeness.** The design reads as John Lennon. Push it off a real person's likeness before this is monetised (see CHARACTER_GUIDE.md).
3. **Series PDF.** It wasn't found in Downloads; the episode list and next-ep teaser still come from the pilot.

## v2 changes (Gato's notes)
1. Posterize 12 → 15 drawings/s (25% less stutter). 2. 3:4 stage; host re-placed (bottom-right hook/verdict, centre for "Sounds fake?",
bottom-left outro); captions move to the side away from him, so nothing sits on his mouth. 3. EP kicker removed.
4. Real photo cut-outs: Redmi phone, Samsung cleanroom, SK hynix DDR5. 5. Inter kinetic captions; India filled from Natural Earth's
India-POV boundaries. 6. Highlighter rebuilt: sized to its word, always completes; data-centre circle is a closed loop.
VO: ElevenLabs "Hartley", take B, directed with audio tags. Captions use ElevenLabs' own word alignment, so they match the VO exactly.
**Free tier = non-commercial + attribution.** Regenerate on a paid plan before monetising.
