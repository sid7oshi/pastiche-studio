# KNOCK-ON · EP 02: "Did GTA 6 cause a $1 billion sick day?"
**Deliverables:** Shorts / Reels / TikTok · 9:16 1080×1920 with a 3:4 graphics stage (y 240–1680) · 45–50 s · 30 fps posterized to 15 · draft for Gato's approval
**Audience / one-line idea:** 18–30 viewers who saw the "GTA flu" posts. They should leave knowing *the multiplication was real, the input was invented, and the money didn't vanish: it changed hands.*
**Build:** same Remotion project as EP01 (`Knock On/`). New composition `KnockOnEp02` in `Knock On/src/ep02/`, reusing `ui.tsx`, `Host.tsx`, `lib.ts` and the VO pipeline (`vo/el_words.py` → `envelope.py` → `check_anchors.py`).

## Pastiche formula
**Vox's explainer grammar** (documents with red underlines, B&W collage, one accent per beat, the recolour reveal) ×
**KNOCK-ON EP01 v2's series kit** (host, six-domino tracker, 3:4 stage, Inter kinetic captions, verdict stamp) ×
**Gawx's handmade red pen** (checklists, strikethroughs and circles on paper) × our signature (Gato's EP01 notes: no text on the host's mouth, real photos over icons, every draw-on completes).
- *Vox* (vox-01/02, STYLEBOOK § Explainer): this episode is a paper trail plus one equation, and that's Vox's home turf.
- *EP01 v2*: a series needs one grammar. Gato already gave notes on this kit, so EP02 starts from v2, not from zero.
- *Gawx red pen* (STYLEBOOK § Film, handmade type): the hero beat is a sum on paper. The red circle on "1.5 M" is the whole argument.

## Targets
| metric | target | from |
|---|---|---|
| length | 45–50 s | series format (EP01 v2: 50.0 s) |
| ASL (hard cuts) | ~4.0 s, 11–13 cuts | vox-01 3.9 s (clean ref); EP01 v2 4.56 s. The open runs tighter (≤3 s) |
| graphic change | every 1–1.5 s | STYLEBOOK § Explainer |
| VO pace | 150–160 WPM, with real pauses | genome 153; Gato picked the slower, paused take (feedback 2026-12-06) |
| animation | 30 fps, on twos = 15 drawings/s, 3-sample blur | feedback 2026-12-06 ("reduce by 25%") |
| look | mid-key cool blueprint; yellow = attention, **red = the invented number / FALSE**, green = money | EP01 v2 palette + Vox one-accent rule |
| loudness | −14 LUFS integrated, TP −1 | platform norm; EP01 v2 −14.5 |
| cuts on hits | ≥ 2× chance | doctrine §5; EP01 v2 reached 0.80 vs 0.27 chance |
| type | Anton headlines · Prata numbers · Inter 800 captions · Manrope sources | EP01 v2 |

Note: the vox-explainer genome median now includes our own EP01 renders (3 of its 5 refs), so it's partly self-referential. I cited the clean refs above.

## Facts and sources (every number on screen carries a SOURCE chip)
| claim in VO | fact | source |
|---|---|---|
| "1.5 million called in sick" | viral claim; **no survey or study behind it** | PolitiFact, 18 Nov 2026 |
| "started in a Spanish article" | earliest $1 B mention: Cadena SER web article, 28 Jul 2025, no source for the figure | PolitiFact (citing Cadena SER) |
| the maths | 1.5 M × 8 h × $83.50/h ≈ $1.0 B (US output per hour worked, 2023) | Our World in Data via PolitiFact |
| "3.9 million already off" | 3.2% daily absence × 121 M full-time workers (2025) | US BLS (CPS) via PolitiFact |
| "moved a day, not lost one" | economists: if it's a day shifted, net impact "pretty near 0"; 1.5 M "quite high"; "social-media clickbait" | N. Huntington-Klein; N. Bloom (Stanford), via PolitiFact |
| PTO was up (optional line) | Nov 19 PTO requests +13% vs a usual day | BambooHR, Oct 2026 |
| "$3.79 billion in a day" | day-one retail sales, 32.5 M units pre-release | Take-Two Interactive IR release; Reuters, 20 Nov 2026 |
| what nobody measured | no published count of actual absences on Nov 19 (as of 6 Dec 2026) | our search; say "nobody has measured it" |

**Verdict: MOSTLY FALSE.** The sum is arithmetic on an unsourced input; the same day sees 3.9 M absences anyway, and economists expect days shifted rather than lost.

## Script v1 (≈125 words, for ElevenLabs "Hartley", same direction style as EP01)
> [curious] One video game… just cost America a billion dollars. [pause] Apparently.
> [sarcastic] One and a half million people called in sick for GTA 6? [warmly] Let's knock it down.
> [curious] That billion first showed up in a Spanish news article… with no source for the number.
> [mischievously] The maths is real, though. One and a half million workers… times eight hours… times eighty-three dollars an hour. One billion.
> [serious] But on a normal day, three point nine million Americans are already off work. And economists say most gamers didn't lose a day… they moved one.
> [surprised] Meanwhile, GTA 6 made three point seven nine billion dollars. In one day.
> [pause] [curious] So… did GTA 6 cause a billion-dollar sick day? [short pause] [warmly] Mostly false. The money didn't vanish… it changed hands.
> [excited] That's the knock-on effect. Follow for the next weird chain.

## Structure (beat sheet, estimated at ~155 WPM; re-timed automatically from the VO alignment)
| time | beat | domino |
|---|---|---|
| 0.0–4.0 | **Hook.** Viral post card (drawn, generic, no real account) + red counter racing to $1,000,000,000. Host bottom-right, one eyebrow up. | |
| 4.0–7.5 | **"Sounds fake?"** Host centre, then the six dominoes drop into the tracker. | |
| 7.5–12 | **Origin.** Map flies Spain → US; a clipping card "CADENA SER · 28 JUL 2025" with a red hand-drawn **SOURCE?** box that stays empty. | 1 tips |
| 12–20 | **The maths.** The equation writes on paper: `1.5 M × 8 h × $83.50 = $1.0 B`, Prata numbers counting. Recolour reveal: "1.5 M" turns red and the red pen circles it. | 2 tips |
| 20–27 | **Normal day.** Isotype grid of 121 M workers, 3.9 M light up yellow, then 1.5 M red beside it (smaller). Calendar card: an X slides from a later day onto Thu 19 Nov ("moved one"). | 3, 4 tip |
| 27–32 | **Twist.** Green $3.79 B counter; coins flow from a WAGES column to a game-box card ("changed hands"). | 5 tips |
| 32–42 | **Verdict.** Host bottom-right, thinking. **MOSTLY FALSE** stamp in red. Pills: NO STUDY BEHIND 1.5 M · 3.9 M ARE OFF ANY DAY · MONEY MOVED, NOT LOST. | 6 tips |
| 42–49 | **Outro.** KNOCK-ON tiles, "Weird chains. Real facts.", next-chain card, sources and credits. Host bottom-left. | |

## Shot / asset list
| # | shot | source | hero device | sound |
|---|---|---|---|---|
| 1 | GTA VI key art (Jason & Lucia) as a halftone cut-out, viral post card + $1 B counter over it | Rockstar official key art (fair use, credited) + Remotion post card (generic UI, no real handle) | red counter, highlighter on "1.5 MILLION" | pop, tick roll, impact on "billion" |
| 2 | host, "Sounds fake?" | Host.tsx (existing rig) | sarcastic mouth/brow | send-swoosh |
| 3 | domino drop → tracker | ui.tsx Domino/Tracker | tips on proof beats | wood-hit per tip |
| 4 | map Spain → USA | MapLayer (world-atlas), Spain + US filled | camera fly, pins | whoosh |
| 5 | Cadena SER clipping | drawn paper card, headline in our type (no logo or screenshot) | red SOURCE? box | paper flip, marker scribble |
| 6 | equation on paper | Remotion; Prata numbers | red-pen circle + strike on 1.5 M | marker, tick per term |
| 7 | isotype worker grid | Remotion SVG | 3.9 M vs 1.5 M blocks | soft clicks |
| 8 | calendar card, X moves | Remotion | X slides to Nov 19 | paper slide |
| 9 | empty office desk photo, then a 2 s GTA VI trailer insert inside a TV/phone frame ("what they were doing instead") | Wikimedia (CC0/CC BY, to find) + Rockstar Trailer 1 or 2, muted | halftone b-roll + credit; trailer framed, never full-bleed | room tone (never trailer audio) |
| 10 | Vice City beat: 2 s trailer clip of the Miami-style skyline under the map's US pin | Rockstar trailer, muted, halftone + blue tint | pin + label VICE CITY = MIAMI | whoosh |
| 11 | $3.79 B counter + coin flow into the GTA VI cover-art card | Remotion + Rockstar cover art (credited) | green accent, coins | kaching, coin pops |
| 12 | verdict stamp + pills | Verdict component (red variant) | MOSTLY FALSE stamp, camera shake | impact |
| 13 | outro | Outro component | logo tiles, next card | riffle, swoosh |

## Risks & licences
- **GTA imagery: Gato's call (6 Dec 2026), real Rockstar art and trailer footage, used as fair-use commentary.** Rules that keep it defensible:
  - **Official sources only:** Rockstar Newswire key art and cover art; Trailer 1 (Dec 2023) and Trailer 2 (May 2025) from Rockstar's own channel.
    No leaks, no gameplay recordings from other creators.
  - **Short and transformed:** each clip ≤ 2–3 s, about 8 s in total (under 20% of the runtime); always framed (TV/phone/card), halftone or tinted,
    with our graphics on top. It's evidence on the table, never the background of the piece.
  - **Never the trailer audio.** The trailers carry licensed songs, which is the fastest Content ID claim there is. Our music bed and SFX only.
  - **Credit on screen:** "FOOTAGE: ROCKSTAR GAMES / TAKE-TWO" on every insert, plus a line in the outro credits.
  - Expect a possible Content ID match or claim. On a claim, swap the insert for the IP-free version (the generic box/controller stays built as a fallback layer).
  - REGISTRY row: Rockstar/Take-Two material = **not licensed, fair use, not client-safe**.
- **Don't launder the rumour.** "1.5 M" and "$1 B" only ever appear labelled CLAIM or in red. The VO says "apparently".
- **Voice:** ElevenLabs free tier (non-commercial + attribution). Credits: 10k/month; EP01 used 1,736, and EP02 needs about 1,800 for two takes. A paid plan is required before monetising.
- **Host likeness** (John Lennon read): still open from EP01.
- **Photos:** log every new image in `assets/REGISTRY.md` before use. CC BY needs an on-screen credit.
- **Next-chain teaser** for EP03 is unknown: the series PDF is still missing. Placeholder card until Gato names it.

## Decisions
- 2026-12-06 · Gato: **use real GTA imagery** (fair-use rules above). Fetched: Trailers 1–2 (video only), key art, Vice City still, logo lockup, VI logo → `assets.md`.
- 2026-12-07 · Gato: GTA is back on as EP02 (build it now; v2 kit, Hartley take B, captions matched). Every episode ships with a sources + YT/IG caption file.
- EP03 = astrology wedding episode (`projects/knockon-ep03-astrology/`, script approved) → the next-chain card.
