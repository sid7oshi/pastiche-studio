# print-taste-2026-12: Gato's graphic / print taste (8 stills)

_Studied 2026-12-12 for the Claude Field Manual (`projects/claude-field-manual/`). Stills, not video: no genome numbers.
Contact sheet: `contact.jpg`. Originals: `img/01…08`. Source: Gato's uploads (moodboard captures; third-party work, reference only, never reuse assets)._

## The eight, one line each (what it does, what we steal)

| # | ref | what it is | steal this (grammar, not assets) |
|---|---|---|---|
| 01 | research canvas | Figma/Cosmos-style board: light grey `#E4E3E1` field, floating white cards, link chips, a Bruegel, a line portrait, flowcharts. **Blue ballpoint handwriting** ("A PLACE TO FOCUS" ↳, "LATERAL THINKING TECHNIQUE" ↑) and a **yellow highlighter swipe** on "TO READ". | The thinking is the layout: cards + hand annotations + arrows. Highlighter on the one phrase that matters. Tiny grey labels above groups ("Map != Territory"). |
| 02 | Kodak Moment grid | Black ground, bento grid of retro packaging, all **Kodak yellow `#F5B400`** with **red/orange/magenta/purple/blue stripe bands**. White sans caption bottom-left: bold name + light line. | Bento grid with even black gutters. ONE brand colour floods everything; the stripe band is the rhythm device. Caption small, bottom-left, two weights. |
| 03 | Purpose & Authenticity | Black, ultra-condensed white headline wall-to-wall, a **mono caps pill** ("MEANING > AESTHETICS…"), warm skin/knit close-up, stacked heavy sans + one **script word** ("Heaven"). | Headline as a wall. Mono pill as the sub-head. Warm ECU texture photo. One script word to break the grotesk. "Meaning > aesthetics" is the thesis. |
| 04 | Expressive Type | Mint `#6FCF8B` + butter `#EFEFA0` corridor, type **distorted into perspective** (A NEW / THING on the walls), quote in the vanishing point, grain, rounded-card on black. | Type *is* the image. Stretch/skew/oversize along a perspective. Small calm quote at the vanishing point. Grain on flats. |
| 05 | "Dumb" design | Off-white, tight negative-tracked grotesk headline, three posters **tossed at angles**, scribbled marker repeats, red handwriting over a face. | Messy on purpose: tilted cards, clashing type, scribble repeats. Chaos stops the scroll, but the caption stays calm and grotesk. |
| 06 | Mascot branding | Line-drawn characters (Roots, Mr. Crumbs), **bubble/inflated type** (CRUMBS), black ink on paper/espresso, stickers. | A friendly character gives the brand a face. Thick black ink line, simple shapes, a little attitude. Bubble type for the mascot's own voice. |
| 07 | Imperfection | Riso/spray-paint chair on pure yellow, marker-drawn gig poster on pink, crayon "Sofa" illustration. | Wobbly lines and hand marks = "a human was here". Spray grain, crayon, misregistration. Hot flat grounds (yellow, pink). |
| 08 | Apple Think Different | Off-white rounded cards on near-black. Hero product photographed on white, **short witty serif line** ("Yum." "Sorry, no beige." "1,000 songs in your pocket."), tiny logo + "Think different." | Radical whitespace + one object + a 2-to-4-word joke in a classic serif. The line does the selling. Small sign-off at the bottom. |

## Through-lines (what ties all eight together)
1. **Meaning > aesthetics.** Every piece has one idea you can say out loud. Decoration never leads.
2. **Black or paper, never grey-mush.** Grounds are near-black `#0E0E0E`, warm paper `#F2EDE4`/`#FAFAF8`, or one flat hot colour.
   No gradients except photographic light.
3. **One flood colour per spread** (Kodak yellow, mint, pink, signal red) plus ink. Colour = chapter.
4. **Type is the hero.** Ultra-condensed heavy grotesk walls, tight-tracked grotesk heads, one classic serif for wit,
   one script word, mono for labels/pills, bubble type for the mascot. Type gets distorted, stacked, oversized.
5. **The hand is visible.** Marker scribbles, ballpoint annotations, highlighter swipes, wobbly ink, crayon, spray grain.
   (Same as ART-DIRECTION §1.4 "texture is honesty" and §1.7 "seams visible": this confirms it for print.)
6. **Controlled chaos.** Tilted cards and collage, but on a grid with clean gutters and a calm caption. Mess inside order.
7. **Containers are rounded cards** on black (refs 03, 04, 08): radius ~3–4% of card width.
8. **Captions are tiny and confident**: bold title + light line, bottom-left, lots of air.

## Build notes (how to make it, learned on the Field Manual)
- Page = HTML/CSS, A4 portrait, `@page {size: A4; margin: 0}`, every page a `section.page` 210×297 mm.
  PDF: Remotion's bundled `chrome-headless-shell` driven over CDP (`projects/claude-field-manual/src/print.mjs`, Node 22 for global
  WebSocket). Its `--print-to-pdf` / `--dump-dom` CLI modes HANG on this Mac (CVDisplayLink error); CDP `Page.printToPDF` works.
  Wait for `document.fonts.ready` + images. `--png` writes per-page proofs: check them on a contact sheet before the PDF.
- Font kit (free stand-ins): Anton (condensed wall) · Inter Tight 800, letter-spacing −0.04em (tight grotesk) ·
  Instrument Serif / EB Garamond (Apple wit) · Space Mono (pills, labels) · Permanent Marker + Caveat (hand) ·
  Rubik Bubbles / Chango (mascot bubble type) · Mrs Saint Delafield (script word).
- Hand wobble on SVG lines: `feTurbulence baseFrequency .02 + feDisplacementMap scale 3`. Grain: SVG noise as an overlay
  at 8–14% `mix-blend-mode: multiply`.
- Images: public-domain museum + NASA at ≥2,400 px via Wikimedia `Special:FilePath?width=`; AIC blocks scripts (Cloudflare),
  Met search endpoint is 410. Downscale to 2,600 px / q86 before the PDF or it balloons.
- Perspective type corridor (ref 04): CSS `rotateY` FAILED (letters overlap). What works: SVG, one `<text>` per letter with
  `textLength` + `lengthAdjust="spacingAndGlyphs"`; height follows the vanishing line `h = H − 2.3·dist-from-edge`, width weight
  `.18 + .82·t^1.7` (fat at the edge, thin at the centre), Anton font-size = h/.86. Butter trapezoid bands drawn as polygons.
- Grain + SVG wobble filters make printToPDF slow (minutes for 24 pages): render proofs with `--no-pdf` while iterating.
