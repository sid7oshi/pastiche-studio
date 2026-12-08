# KNOCK-ON · EP 03: astrology
> **Shipped: v3, "Half of India is cursed. By maths." → `script_v3.md`** (8 Dec: Manglik taboo, MMH flow, case-file court beat, measured mix). v2 (wedding costs) became its back half; v1 (billionaires) below is the alternate.

## v1 (alternate): "Why do billionaires use astrology?"
**Deliverables:** Shorts / Reels / TikTok · 9:16 1080×1920, 3:4 graphics stage (y 240–1680) · 46–49 s · 30 fps posterized to 15 · draft for Gato's approval
**Replaces:** the GTA episode (shelved 6 Dec 2026, Gato: "no premise, false and boring" → `projects/knockon-shelved-gta/`).
**Build:** same Remotion project. New composition `KnockOnEp03` in `Knock On/src/ep03/`, reusing `ui.tsx`, `Host.tsx`, `lib.ts`,
`MapLayer.tsx` (India POV fill is already built) and the VO pipeline (`vo/el_words.py` → `envelope.py` → `check_anchors.py`).

## Premise (one line)
**Astrology works. Just not through the stars. It works through people.** It *feels* true (Barnum effect), belief *moves real money*
(Diwali Muhurat trading, the full-moon dip), and your birth month *really does* predict things (school cutoffs). The stars themselves score chance.
So both camps are half right: *the sceptics are right about the planets; the believers are right about the money.*
Audience: 18–30, half of them read their horoscope "for fun", half roll their eyes. Each side leaves with a fact that surprises it.

Why this beats the GTA brief: the payoff is a **true, surprising mechanism**, not a deflating "mostly false". Every beat is a mini knock-on chain
(belief → behaviour → measurable effect), which is what the series is about.

## Pastiche formula
**Vox's explainer grammar** (documents, red underlines, B&W collage, one accent per beat) ×
**KNOCK-ON EP01 v2's series kit** (host, six-domino tracker, 3:4 stage, Inter kinetic captions, verdict stamp) ×
**Gawx's handmade red pen** (scores, circles and strikethroughs on paper). Signature: Gato's EP01 notes (real photos over icons,
the country in the story gets a full fill, every draw-on completes, no text over the host's mouth).
- *Vox*: four studies and one myth is a paper trail; the zodiac wheel is the recurring "map" that each fact cracks open.
- *EP01 v2*: one series grammar; Gato already signed off on the kit.
- *Gawx red pen*: the double-blind result and the 4.26/5 score are marks on paper, and the pen is the sceptic's voice.

## Targets
| metric | target | from |
|---|---|---|
| length | 46–49 s (VO ≈ 47 s + 1.9 s tail, cap 50) | series format; 135 words at Hartley's measured 168 WPM |
| ASL (hard cuts) | ~4.0 s, 11–13 cuts; open ≤3 s | vox-01 3.9 s; EP01 v2 4.56 s |
| graphic change | every 1–1.5 s | STYLEBOOK § Explainer |
| animation | 30 fps on twos (15 dps), 3-sample blur | feedback 2026-12-06 |
| look | blueprint mid-key; **gold = the stars/astrology claim**, yellow = attention, red = sceptic's pen / chance, green = money | EP01 palette + Vox one-accent rule |
| loudness | −14 LUFS, TP −1 | platform norm |
| cuts on hits | ≥ 2× chance | EP01 v2: 0.80 vs 0.27 |
| type | Anton headlines · Prata numbers · Inter 800 captions · Manrope sources | EP01 v2 |

## Facts and sources (every number on screen carries a SOURCE chip)
| VO claim | fact | source |
|---|---|---|
| "J.P. Morgan probably never said that" | earliest printed version found: Sydney Omarr, **1989**, 76 years after Morgan died. Morgan Library: no correspondence or datebook entries with his supposed astrologer Evangeline Adams; the claim comes from her own 1926 memoir | Karen Christino, "J.P. Morgan and Astrology"; W. Friedman, *Fortune Tellers* (Princeton UP, 2013) |
| "same 'personal' horoscope… 4.3 out of 5" | 39 students, identical sketch from a newsstand astrology book, mean accuracy rating **4.26/5** (table: 16×5, 18×4, 4×3, 1×2) | B. Forer (1949), *J. Abnormal & Social Psych.* 44(1):118–123 |
| "India's stock markets open for a special lucky hour" | **Muhurat trading**: NSE, BSE and MCX open a special session on Diwali Laxmi Pujan; 2026: **Sun 8 Nov, 2:20–3:30 pm**, start of Samvat 2083 | Moneycontrol, 8 Nov 2026; Groww |
| "in 48 countries, stocks do worse around a full moon" | returns lower around full moons than new moons, **3–5% a year**; not explained by volatility, volume or macro news; authors' hypothesis: mood | Yuan, Zheng & Zhu (2006), *J. Empirical Finance*, "Are investors moonstruck?" |
| "August-born kids… 34% likelier to get an ADHD diagnosis" | US states with a 1 Sept school cutoff: **85.1 vs 63.6 per 10,000** (Aug vs Sep born), 407,000+ children born 2007–09 | Layton, Jena et al. (2018), *NEJM* 379:2122–30 |
| (visual) birth month and pro hockey | hockey rosters: Jan–Mar born **41.5%** vs Oct–Dec **9.7%** (4× more) | "40 years of relative age effects" (2025 review, PMC11841377), after Barnsley et al. (1985) |
| "In a double-blind test, astrologers scored… chance" | astrologers matched natal charts to CPI personality profiles at the chance rate (1 in 3; they predicted ≥1 in 2), 3.3 SD below their own prediction | S. Carlson (1985), *Nature* 318:419–425 |
| (on-screen, optional) time twins | 2,000+ people born minutes apart in London, March 1958: no similarity across 110 variables | Dean & Kelly (2003), *J. Consciousness Studies* 10(6–7) |
| (on-screen, optional) how many use it | **28%** of US adults consult astrology at least yearly, mostly "for fun" | Pew Research, 21 May 2025 |
| (B-roll, optional) power uses it | Reagan White House schedules cleared with astrologer Joan Quigley; the 1985 swearing-in timed to 11:56:50 pm | D. Regan, *For the Record* (1988); *Time*, 16 May 1988 |

Careful wording: Morgan = "probably never said", not "never". Moon effect = correlation, "mood" is the paper's hypothesis. ADHD = diagnosis rate, not ADHD itself, and only in states with a September cutoff (on the chip). Carlson has a disputed reanalysis (Ertel 2009); the replication by McGrew & McFall also found nothing. Stick with "scored chance".

**Verdict stamp:** `IT WORKS · ON PEOPLE` (gold stamp), with a red-pen strike through `THE STARS`.

## Script v1 (135 words, Hartley, eleven_v4 tags) → `vo/script_v1_billionaires.txt`
> [curious] "Millionaires don't use astrology. Billionaires do." [pause] J.P. Morgan probably never said that.
> [mischievously] Here's the weird part… astrology kind of works. Just not because of the stars.
> [curious] A psychologist gave a whole class the same "personal" horoscope. Average rating? Four point three out of five.
> [serious] Every Diwali, India's stock markets open for a special lucky hour. And in forty-eight countries, stocks do worse around a full moon. Mood, not gravity.
> [surprised] Even your birth month predicts things. August-born American kids are thirty-four percent likelier to get an ADHD diagnosis than September kids. Not the stars… the school cutoff makes them the youngest in class.
> [curious] The stars themselves? In a double-blind test, astrologers scored… chance.
> [warmly] The sceptics are right about the planets. [short pause] The believers are right about the money.
> [excited] That's the knock-on effect. Follow for the next weird chain.

## Structure (estimated at 168 WPM; re-timed from the VO alignment)
| time | beat | domino |
|---|---|---|
| 0–5 | **Hook.** The quote types on in Anton over a halftone J.P. Morgan portrait, gold. On "probably never", a red stamp: `NO RECORD BEFORE 1989`. Host bottom-right, one eyebrow up. | |
| 5–10 | **Premise.** A gold zodiac wheel spins in; on "not because of the stars" it cracks into three segments labelled FEELS TRUE · MOVES MONEY · BIRTH MONTH. Six dominoes drop into the tracker. | |
| 10–16 | **Feels true.** 39 identical paper slips fan out (same text, different names); score bar climbs to **4.26 / 5**; red pen circles "identical". | 1 |
| 16–25 | **Moves money.** India POV map, Mumbai pin, photo card (BSE building), chip `MUHURAT · 8 NOV 2026 · 2:20–3:30 PM`. Then a full-moon photo (NASA, PD); a dimmed globe with a `48 COUNTRIES` counter; return bar dips **−3 to −5% / yr**; caption "mood, not gravity". | 2, 3 |
| 25–35 | **Birth month.** A class line-up by birth month, a cutoff line at 1 Sept; the August kid is the smallest, red circle. Bars **85.1 vs 63.6 per 10,000** → **+34%**. 1 s insert: hockey roster bar Q1 41.5% vs Q4 9.7%. | 4 |
| 35–40 | **The stars.** *Nature* 1985 card in our type; three sealed envelopes, a chance line at 1/3, the astrologers' dot lands on it; red pen writes CHANCE. | 5 |
| 40–45 | **Verdict.** Split: planets (red strike) │ money (green). Stamp `IT WORKS · ON PEOPLE`. Host centre, warm. | 6 |
| 45–48 | **Outro.** KNOCK-ON tiles, "Weird chains. Real facts.", next-chain card, sources and credits. | |

## Shot / asset list (all IP-free; log in `assets/REGISTRY.md` before use)
| # | shot | source to fetch | licence | sound |
|---|---|---|---|---|
| 1 | J.P. Morgan portrait (Pach Bros, c.1902) | Wikimedia Commons | public domain | pop, typewriter |
| 2 | Evangeline Adams photo (optional, hook) | Wikimedia / LoC | PD (pre-1929) | |
| 3 | zodiac wheel | drawn in Remotion SVG | ours | shimmer, crack |
| 4 | paper slips + score bar | Remotion | ours | paper flicks, ticks |
| 5 | BSE building, Dalal Street | Wikimedia Commons | CC BY-SA (credit) | crowd bell |
| 6 | India POV map + Mumbai pin | MapLayer (Natural Earth) | PD | whoosh |
| 7 | full moon | NASA (LRO/Apollo) | PD | low swell |
| 8 | class line-up silhouettes | Remotion SVG | ours | soft clicks |
| 9 | hockey roster bars | Remotion | ours | puck hit |
| 10 | *Nature* card, envelopes, red pen | Remotion (no journal page scans) | ours | marker scribble |
| 11 | verdict stamp + split | Verdict component (gold variant) | ours | impact |
| 12 | outro | Outro component | ours | riffle, swoosh |

## Risks
- **Tone:** never mock believers (28% of the audience). The closing line flatters both camps on purpose.
- **Medical claim:** ADHD line is about *diagnosis rates*; say "get diagnosed", never "have ADHD".
- **Voice:** ElevenLabs free tier (non-commercial + attribution). ~6,500 credits left this month; two takes of this script ≈ 1,900.
- **Host likeness** (Lennon read) and EP03 topic: still open from EP01.

## Decisions
- 2026-12-06 · Gato: GTA episode shelved ("no premise, false and boring"); EP02 = astrology, premise "works through people, not the stars".
- Open: approve script v1 → generate 2 Hartley takes.
