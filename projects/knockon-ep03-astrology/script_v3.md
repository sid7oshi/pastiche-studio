# KNOCK-ON EP03 · v3 (shipped draft): "Half of India is cursed. By maths."
Approved direction 2026-12-08 (Gato): softer hook · ~1.5 s MMH flow · host only for verdict + outro · court case as a REC/HUD case file.
Brief from Gato: keep the series look (retro *elements*: CRT, light grain, shake; not a retro restyle), take it up a notch,
"controversial but not fake news" (a taboo people have an opinion on), no begging for likes, fix EP02's hot bed and weak ducking.
Sources + fact map: `description.md` (8 numbered sources). VO: Hartley (ElevenLabs), one take, `Knock On/vo/ep03/script.txt`.

## Why this script (the controversy is the *question*, not a claim)
Manglik dosha is a live taboo: families reject matches over it, and everyone has an opinion. The script never says "astrology is fake".
It shows the rule's arithmetic (5 of 12 houses ≈ 42%), what the rule has done (a tree "wedding", a court asking astrologers about a woman's chart),
how astrologers scored in a controlled test (17.25/40 vs 20 for a coin), and what it still costs (52 lakh weddings jammed onto muhurat dates).
The verdict is ours and labelled as ours. The closing line is a question both camps answer in the comments. No CTA.

## Beats (times from the take-A alignment)
| t (s) | VO | picture (MMH device → KNOCK-ON version) |
|---|---|---|
| 0.0 | Half of India is cursed. | word slams HALF / OF INDIA sandwiching a real wedding photo |
| 1.4 | | red-washed Mars + CURSED. stamp · negative flash (½ strength) |
| 2.6 | By maths. | 1-frame black breath → typewriter "BY MATHS." then 5 ÷ 12 |
| 3.9 | Mars sits in one of twelve houses of your kundli. | Mars photo sandwich → North-Indian kundli, 12 houses tick on |
| 6.7 | Five count as bad. That's 42% of everyone. | houses 1/4/7/8/12 turn red → counter + 100-person grid |
| 10.2 | Some traditions count six. That's half. | 50% split |
| 13.3 | The fix? Marry a tree first. | typewriter THE FIX? → peepal trunk photo, **real marigold garland cut-out drops on and swings** |
| 15.5 | In 2023, a High Court asked a university's astrologers to check a woman's chart. | REC/HUD case file: typed rows, tracking boxes, BAIL HEARING context |
| 22.5 | The man said he couldn't marry her… she was Manglik. | tracking box on the claim, never on the woman (never named) |
| 23.5 | The Supreme Court stayed it. | SC photo + STAYED stamp 3 JUN 2023 · negative flash |
| 25.2 | In Pune, astrologers tried to sort 200 charts… | 200 tiles scatter then sort into two labelled piles |
| 31.4 | No better than a coin toss. | coin flip above bars: 17.25 vs 20 out of 40 |
| 33.2 | Yet this season, 52 lakh weddings… | music drop + black breath → YET → 52 LAKH / photo / WEDDINGS sandwich |
| 35.9 | …squeeze onto the dates the planets picked. | funnel of rings into MUHURAT DATES, planets orbit |
| 38.1 | Verdict? Mars can't ruin a marriage. | host enters (first time) · verdict card + stamp |
| 40.6 | It can still cancel one. | music drop · pheras photo cropped to hands + fire (no faces) · CANCEL ONE. stamp · negative flash |
| 42.2 | That's the knock-on effect. | KNOCK-ON EFFECT, 7 dominoes fall |
| 43.6 | Would you marry someone your kundli rejected? | YES / NO card · "sources + full context in the description" |

## Measured (v1 render, `style/references/knockon-ep03-v1`)
ASL 1.23 s (target ~1.5) · 47.5 cuts/min · cuts on onsets 0.395 vs 0.31 chance (1.27×, MMH's own range 1.2–1.4×) · 39 shots · −14.5 LUFS, TP −1.2.
Mix (`Knock On/vo/check_mix.py`): bed 22.1 LU under the VO (median), never closer than 13.5 (p5) · SFX ≥ 8.6 dB under words → **PASS**.
EP02 for comparison: bed ~8.7 LU under, 1.0 at its closest (that was the "bg too loud" note).

## v2 change (2026-12-08, Gato: "use real assets, even for the garland")
The drawn bead garland is gone: a CC0 photo of marigold garlands hung on a trunk (Julyroy, Wikimedia Commons), cut out on-device with
Apple Vision (`Knock On/tools/cutout.swift`), hangs over the frame edge with a white sticker outline, drops on "tree" and swings to rest.
SFX: whoosh + one landing pop (the six bead pops went with the drawing).
