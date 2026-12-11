# Build notes: Claude Field Manual v1 (2026-12-12)

- Output: `~/Desktop/Zeta files/claude-field-manual/field-manual.pdf` (24 A4 pages). Source copy here in `src/` (images live in
  the Zeta folder `web/`, 9 public-domain scans at 2,600 px, registered in `assets/REGISTRY.md`).
- Rebuild: `cd ~/Desktop/Zeta\ files/claude-field-manual && ~/.nvm/versions/node/v22.22.2/bin/node print.mjs --png` (proofs in `proof/`).
- Inventory: `data.js` is copied by hand from the live skill / agent / connector lists (816 on 12 Dec 2026). Re-run it when plugins change.
- Spread → reference map: cover + Build + Pin-this = Kodak (02) · intro + Ship = Apple (08) · contents, loop, Life = research canvas (01)
  · crew = mascot (06) · Think = Purpose & Authenticity (03) · Design = Expressive Type (04) · Check = Imperfection (07) · Make = "Dumb" (05).
- Mascot **Index** (an index card with legs and a pencil) is an SVG `<symbol id="pip">` with a wobble filter. Reusable for Pastiche boards.
- Proof pass fixed: CSS-3D type corridor → SVG textLength letters · absolute text collisions (Life header vs image, Build red cell,
  Think hand note) · dead space at page bottoms (Ship got the "It always asks first" card) · index overflow moves single lines, not groups.
- Open: Gato's verdict on v1 → `memory/feedback.md`. Poster / fold-out infographic parked (Recipes spread is the seed).

## v2 (2026-12-12, same day): rebuilt after Gato's verdict
- Verdict: v1 had overlapping type and was a collage (one reference per chapter). Rule promoted to STYLEBOOK § Signature 1: **Blend, don't collage.**
- System: one paper ground (yellow only on covers and the pull-out) · 3 typefaces: Instrument Serif to say it, Inter Tight to read it,
  Space Mono to type it, plus Caveat for one pen note · each chapter takes the next Kodak-stripe colour · two templates only:
  an opener (photo + one-line hook + progress tracker) and a moves page (10 "reach for it when…" cards + a "try tonight" box).
- "Addictive" devices: a colour rail that fills as you read, numbered moves 01–26 to tick off, a "Next →" teaser in every footer,
  and the pull-out cheat sheet.
- Every text block flows in flex/grid; nothing text-bearing is absolutely positioned. `window.__qa()` checks text-run overlaps,
  off-page text and overflow, and print.mjs prints it. It must be `[]` before export.
- PDF gotcha: printToPDF of the whole 24-page book hangs in chrome-headless-shell (8 pages at once already hangs), while a single
  page takes 0.1 s. Fix: `ONLY=<n>` exports one page at a time, then `pdfunite parts/p*.pdf field-manual.pdf`.
- Index fill must wait for `document.fonts.ready`, or line counts are computed with fallback fonts and the text spills off the page.
- `const top` in page scripts clashes with `window.top` (SyntaxError, blank render). Don't name globals top/name/parent/self.
