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
