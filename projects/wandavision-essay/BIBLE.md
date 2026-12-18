# STAY TUNED: WandaVision and the History of American Television — essay bible

> The ONE file a Part 2 session reads (plus `script_p2.md`). Everything that must match across parts lives here.
> Brief: `~/Desktop/Sem 5 FLAME/Video Essay Screen Studies/Video Essay - WandaVision (1).pdf` (8–10 min; rubric below).
> Coursework only. Never uploaded publicly. Clips used for criticism/education (fair dealing), logged in `assets/REGISTRY.md`.

## Thesis
Every sitcom promises a reset: trouble enters the home and is gone in 22 minutes. WandaVision turns that convention into
Wanda's coping mechanism. Each decade's form is a different way to keep grief out of the living room, and the series is the
story of those forms failing one by one, until it arrives at the only form with no reset at all: serialised prestige TV and
the MCU, where grief has to be carried, not cancelled.
Critical verdict (Part 2 close): homage AND critique. Hutcheon's parody ("repetition with critical difference"), not Jameson's
blank pastiche: the seams are the point. Wanda's nostalgia is Boym's *restorative* (rebuild the lost home); the show's is
*reflective* (it shows the cracks). End on a question (house law).

## Structure (2 × ~4:30 = 9:00)
**Part 1 — THE RESET** (network era): cold open (ep8 child Wanda + Dick Van Dyke) → thesis → 1950s context + ep1
("Stop it.") → 1960s fantastic family sitcom + ep2 (red helicopter, rewind) → ads as the unconscious (Toastmate/Strücker)
→ 1970s colour, Brady vs Lear + ep3 (Geraldine ejected) → hinge ep4 (widescreen MCU; SWORD watches on an old TV) → "In part two, they stop working."
**Part 2 — THE RERUN ENDS** ("Previously on…" bumper): 1980s multichannel transition (Lotz), Family Ties/Full House (a sitcom
built on a dead mother), ep5 (Vision fights over the credits, recast Pietro) → 1990s–2000s single-camera, laugh track dies,
Malcolm, ep6 (kids address camera; Vision at the Hex edge) → 2010s mockumentary (Mills' comedy vérité), Office/Modern Family,
ep7 confessionals (the form interrogates her) + Agatha theme → prestige/serial/streaming (Mittell, Disney+), ep8 memory
episode + "What is grief, if not love persevering?" → ep9 widescreen finale, no reset → verdict + question → works cited.

## Sources (on-screen lower thirds + works-cited card)
- Lynn Spigel, *Make Room for TV: Television and the Family Ideal in Postwar America* (1992); *Welcome to the Dreamhouse* (2001: "fantastic family sitcoms").
- Amanda D. Lotz, *The Television Will Be Revolutionized* (2007; 2nd ed. 2014): network era → multi-channel transition → post-network.
- Jason Mittell, *Complex TV: The Poetics of Contemporary Television Storytelling* (2015).
- Brett Mills, "Comedy vérité: contemporary sitcom form", *Screen* 45.1 (2004).
- Linda Hutcheon, *A Theory of Parody* (1985). Fredric Jameson, *Postmodernism, or, the Cultural Logic of Late Capitalism* (1991).
- Svetlana Boym, *The Future of Nostalgia* (2001). Betty Friedan, *The Feminine Mystique* (1963).
- WandaVision (Disney+, 2021), created by Jac Schaeffer, dir. Matt Shakman, DP Jess Hall. Ep1 taped before a live studio audience.

## Design system (Apple HIG × Pastiche stylebook)
- Canvas **1440×1080, 4:3, 24 fps**. Safe margins 96 px sides / 80 px top-bottom. Remotion comps `WV01`, `WV02` in `Knock On/src/wv/`.
- Type (system files, on-device): **SF Pro** (`SFNS.ttf`, variable) for titles (Display, 600–700, tracking −0.02 to −0.04em)
  and body (Text, 400–500); **New York** (`NewYork.ttf` / Italic) for scholar quotes and year numerals; **SF Mono** (`SFNSMono.ttf`)
  for metadata: caps, +0.08em, 18–20 px ("S1 · E1 — 1950s — 4:3 — LIVE AUDIENCE").
- Colour: ink `#0B0B0C`, paper `#F5F5F7`, secondary `#86868B`, hairline `rgba(255,255,255,.18)`.
  **One accent: red `#FF453A` = the intrusion of the real** (helicopter, Ultron, Hex edge). Used ≤1×/minute. Era chrome:
  B&W UI until the 1970s chapter, where the UI gains colour (mirrors ep3's colour flood).
- Footage: always native aspect inside the 4:3 frame. 16:9 and 2.39 arrive letterboxed: the bars ARE the argument.
- Comparisons: diptych, two panels, 24 px gutter, SF Mono label under each (SHOW · NETWORK · YEAR).
- Annotations: a hairline callout + SF Pro Text 26 px label arrives on the stressed word (Vox device, ≤3 on screen).
- Lower-left source tag on every clip (SF Mono 16 px, 60% white). No boxes; soft bottom scrim only under text.
- Motion: 12-frame fade + 10 px rise, ease `bezier(.25,.1,.25,1)`; slow push 1.00→1.035 on holds; grain 0.15 everywhere;
  CRT curvature only on screens-within-screens. Transitions = period bumpers (channel static, "Please stand by", rewind),
  redrawn minimal. Blend, don't collage.
- Pacing: ASL ~3.5 s (vox-explainer genome 3.76 s); sync-sound evidence holds 3–10 s; graphic change every 1–1.5 s under VO.

## VO (must match across parts)
Voice **Gato's clone** `mkQLOxKQsq0YVwHQUTDi` (ElevenLabs Starter), model **eleven_v4** with emotion tags, ONE take per part (Gato: don't spend credits freely). Hartley P1 take kept as backup only.
Text rules: numbers as words, no em dashes, no [tags]. Credits: free tier 10k/mo; on 2026-12-18 3,789 left → Part 1 only.
Part 2 = scratch VO (macOS `say -v Daniel`) until reset (~2027-01-06) or Starter plan; then regenerate and rebuild timing.
Mix law: bed ≥17 LU under VO, SFX ≥6 dB under words, clip sync-sound ducked to −20 dB under VO, full level in evidence holds.
Master: −14.2 LUFS / TP −1.4.

## Rubric map (keep current; timestamps filled after render)
Historical understanding 20 · formal analysis 20 · storytelling conventions 15 · contextualising eras 15 ·
comparative/critical 15 · AV evidence 5 · argument/structure 5 · craft 5.
