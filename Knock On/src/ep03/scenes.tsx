/**
 * EP03 "Half of India is cursed. By maths." · scenes.
 * Flow pastiched from Metro Media House (word-locked slams, type–photo sandwiches, red washes, typewriter, REC/HUD
 * case file, tile scatter, stamps) inside the KNOCK-ON paper look (blueprint, paper cut-outs, boil, 15 fps drawings).
 * One device per beat, at half MMH strength (feedback.md: clean > clever).
 */
import React from 'react';
import { Img, staticFile } from 'remotion';
import { C, pop, prog, clamp, easeOut, easeIn, easeInOut, boilT, kf, snap, rand } from '../lib';
import { Paper, Source, Credit, Draw, Domino, FONT, P } from '../ui';
import { T, S } from './timing';

export const GOLD = '#F2B53A';
const RED = C.red;
const inS = (t: number, a: number, b: number) => t >= a && t < b;
const MONO = '"Courier New", Courier, monospace';
const CR = {
  mars: 'PHOTO: NASA / USGS (VIKING) · PUBLIC DOMAIN',
  peepal: 'PHOTOS: TREE ADITYAMADHAV83 (CC BY-SA 3.0) · GARLAND JULYROY (CC0) / WIKIMEDIA COMMONS',
  court: 'PHOTO: SUBHASHISH PANIGRAHI / WIKIMEDIA COMMONS · CC BY-SA 4.0',
  wedding: 'PHOTO: MATTHEW T RADER / WIKIMEDIA COMMONS · CC BY-SA 4.0',
  phere: 'PHOTO: BHUMISH143 / WIKIMEDIA COMMONS · CC BY-SA 4.0',
};

/* ------------------------------------------------------------------ devices */

/** MMH word slam: lands hard on its word (1.28 → 1 in 0.1 s, no blur), poster stroke + hard shadow. */
const Slam: React.FC<P & { text: string; t0: number; y: number; size: number; color?: string; rot?: number; x?: number; w?: number; t1?: number; align?: 'center' | 'left' }> = ({
  t, step, text, t0, y, size, color = C.paper, rot = 0, x = 0, w = 1080, t1 = 999, align = 'center',
}) => {
  if (t < t0 || t >= t1) return null;
  const z = easeOut(prog(t, t0, 0.1));
  return (
    <div style={{ position: 'absolute', left: x, top: y, width: w, textAlign: align, fontFamily: FONT.head, fontSize: size, lineHeight: 0.95,
      color, letterSpacing: 1, transform: `${boilT(step, 300 + Math.round(t0 * 10), 0.8)} rotate(${rot}deg) scale(${1.28 - 0.28 * z})`,
      textShadow: `7px 8px 0 ${C.shadow}`, WebkitTextStroke: `${Math.max(8, size * 0.09)}px ${C.navy}`, paintOrder: 'stroke fill', whiteSpace: 'pre' }}>
      {text}
    </div>
  );
};

/** Typewriter with a block cursor (characters never smear: driven by snapped time). */
const Typer: React.FC<P & { text: string; t0: number; cps?: number; x?: number; y: number; size: number; color?: string; font?: string; w?: number; cursorUntil?: number }> = ({
  t, text, t0, cps = 16, x = 0, y, size, color = C.paper, font = MONO, w = 1080, cursorUntil = 999,
}) => {
  if (t < t0) return null;
  const ts = snap(t);
  const n = Math.min(text.length, Math.floor((ts - t0) * cps) + 1);
  const typing = n < text.length;
  const on = (typing || Math.floor(ts * 2.2) % 2 === 0) && t < cursorUntil;
  return (
    <div style={{ position: 'absolute', left: x, top: y, width: w, textAlign: 'center', fontFamily: font, fontWeight: 700, fontSize: size,
      color, letterSpacing: 2, whiteSpace: 'pre', textShadow: `5px 6px 0 ${C.shadow}` }}>
      {text.slice(0, n)}
      <span style={{ display: 'inline-block', width: size * 0.55, height: size * 0.9, marginLeft: 6, verticalAlign: '-8%', background: color, opacity: on ? 1 : 0 }} />
    </div>
  );
};

/** A photo in the house treatment. tone: mono (grey + blue screen), red (MMH monochrome red wash), warm (muted colour). */
const Shot: React.FC<{
  src: string; x: number; y: number; w: number; h: number; s: number; step: number; seed: number;
  rot?: number; push?: number; pos?: string; origin?: string; tone?: 'mono' | 'red' | 'warm'; border?: boolean; children?: React.ReactNode;
}> = ({ src, x, y, w, h, s, step, seed, rot = 0, push = 1, pos = 'center', origin = 'center', tone = 'mono', border = true, children }) =>
  s <= 0.001 ? null : (
    <div style={{ position: 'absolute', left: x, top: y, width: w, height: h, overflow: 'hidden', background: '#222',
      transform: `${boilT(step, seed, border ? 1 : 0.4)} rotate(${rot}deg) scale(${s})`,
      border: border ? '14px solid #F7F4EE' : undefined, boxShadow: border ? `12px 14px 0 ${C.shadow}` : undefined }}>
      <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transform: `scale(${push})`, transformOrigin: origin,
        filter: tone === 'warm' ? 'saturate(0.7) contrast(1.18) brightness(1.03)' : 'grayscale(1) contrast(1.45) brightness(1.06)' }} />
      <div style={{ position: 'absolute', inset: 0, backgroundImage: 'radial-gradient(rgba(10,10,10,0.4) 1.3px, transparent 1.8px)', backgroundSize: '6px 6px', mixBlendMode: 'multiply' }} />
      {tone === 'mono' && <div style={{ position: 'absolute', inset: 0, background: C.blue, mixBlendMode: 'screen', opacity: 0.18 }} />}
      {tone === 'red' && <div style={{ position: 'absolute', inset: 0, background: RED, mixBlendMode: 'multiply', opacity: 0.92 }} />}
      {tone === 'red' && <div style={{ position: 'absolute', inset: 0, background: '#ff6a4d', mixBlendMode: 'screen', opacity: 0.25 }} />}
      {children}
    </div>
  );

/** CRT layer: scanlines + a slow rolling light bar (only on screens: REC frame, photo inserts). */
export const Scan: React.FC<{ t: number; opacity?: number }> = ({ t, opacity = 1 }) => (
  <>
    <div style={{ position: 'absolute', inset: 0, opacity: 0.55 * opacity, backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.38) 0px, rgba(0,0,0,0.38) 2px, transparent 2px, transparent 5px)' }} />
    <div style={{ position: 'absolute', left: 0, right: 0, height: 160, top: `${((t * 0.35) % 1.2) * 100 - 10}%`, opacity: 0.12 * opacity,
      background: 'linear-gradient(180deg, transparent, rgba(255,255,255,0.9), transparent)' }} />
  </>
);

/** Red rubber stamp: thuds in (1.6 → 1 in 0.12 s), ink texture via paper multiply. */
const Stamp: React.FC<P & { text: string; t0: number; x: number; y: number; size: number; rot?: number; sub?: string; color?: string }> = ({
  t, step, text, t0, x, y, size, rot = -8, sub, color = RED,
}) => {
  if (t < t0) return null;
  const z = easeIn(prog(t, t0, 0.12));
  return (
    <div style={{ position: 'absolute', left: x, top: y, transform: `${boilT(step, 909, 0.6)} rotate(${rot}deg) scale(${1.6 - 0.6 * z})`,
      transformOrigin: 'center', opacity: 0.35 + 0.65 * z, border: `${size * 0.09}px solid ${color}`, borderRadius: 10, padding: `${size * 0.05}px ${size * 0.22}px`,
      color, fontFamily: FONT.head, fontSize: size, lineHeight: 1.05, letterSpacing: 4, textAlign: 'center', background: 'rgba(242,237,228,0.88)',
      backgroundImage: `url(${staticFile('img/paper.jpg')})`, backgroundBlendMode: 'multiply', backgroundSize: '400px', whiteSpace: 'pre',
      boxShadow: `8px 10px 0 ${C.shadow}` }}>
      {text}
      {sub && <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: size * 0.24, letterSpacing: 3, marginTop: 4 }}>{sub}</div>}
    </div>
  );
};

/* ------------------------------------------------------------------ kundli (North Indian chart, 12 houses) */
const HOUSES: Record<number, [number, number][]> = {
  1: [[0.5, 0], [0.75, 0.25], [0.5, 0.5], [0.25, 0.25]], 2: [[0, 0], [0.5, 0], [0.25, 0.25]], 3: [[0, 0], [0.25, 0.25], [0, 0.5]],
  4: [[0, 0.5], [0.25, 0.25], [0.5, 0.5], [0.25, 0.75]], 5: [[0, 0.5], [0.25, 0.75], [0, 1]], 6: [[0, 1], [0.25, 0.75], [0.5, 1]],
  7: [[0.5, 1], [0.25, 0.75], [0.5, 0.5], [0.75, 0.75]], 8: [[0.5, 1], [0.75, 0.75], [1, 1]], 9: [[1, 1], [0.75, 0.75], [1, 0.5]],
  10: [[1, 0.5], [0.75, 0.75], [0.5, 0.5], [0.75, 0.25]], 11: [[1, 0.5], [0.75, 0.25], [1, 0]], 12: [[1, 0], [0.75, 0.25], [0.5, 0]],
};
const centroid = (h: number) => {
  const p = HOUSES[h];
  return [p.reduce((a, q) => a + q[0], 0) / p.length, p.reduce((a, q) => a + q[1], 0) / p.length];
};
export const MANGLIK_HOUSES = [1, 4, 7, 8, 12];

const Kundli: React.FC<P & { x: number; y: number; size: number; s: number; drawAt: number; numsAt: number; red: Record<number, number>; marsAt?: number; seed: number }> = ({
  t, step, x, y, size, s, drawAt, numsAt, red, marsAt, seed,
}) => {
  if (s <= 0.001) return null;
  const d = (a: number) => easeInOut(prog(t, drawAt + a, 0.35));
  const L = size;
  const path = (pts: [number, number][]) => pts.map((q, i) => `${i ? 'L' : 'M'} ${q[0] * L} ${q[1] * L}`).join(' ') + ' Z';
  const [mx, my] = centroid(1);
  return (
    <Paper x={x} y={y} w={size + 60} h={size + 60} s={s} step={step} seed={seed} radius={6}>
      <svg width={size + 60} height={size + 60} style={{ position: 'absolute', left: 0, top: 0 }}>
        <g transform="translate(30 30)">
          {Object.keys(HOUSES).map((k) => {
            const h = Number(k);
            const tr = red[h];
            if (tr === undefined || t < tr) return null;
            const flash = t < tr + 0.07;
            return <path key={h} d={path(HOUSES[h])} fill={flash ? C.yellow : RED} opacity={0.92} />;
          })}
          <Draw d={`M 0 0 L ${L} 0 L ${L} ${L} L 0 ${L} Z`} p={d(0)} color={C.ink} width={7} />
          <Draw d={`M 0 0 L ${L} ${L}`} p={d(0.08)} color={C.ink} width={6} />
          <Draw d={`M ${L} 0 L 0 ${L}`} p={d(0.12)} color={C.ink} width={6} />
          <Draw d={`M ${L / 2} 0 L ${L} ${L / 2} L ${L / 2} ${L} L 0 ${L / 2} Z`} p={d(0.18)} color={C.ink} width={6} />
          {Array.from({ length: 12 }, (_, i) => {
            const h = i + 1;
            const [cx, cy] = centroid(h);
            const on = pop(t, numsAt + i * 0.045, 0.25);
            const isRed = red[h] !== undefined && t >= red[h];
            return on > 0 ? (
              <text key={h} x={cx * L} y={cy * L + L * 0.03} textAnchor="middle" fontFamily="Prata, Georgia, serif" fontSize={L * 0.085}
                fill={isRed ? C.paper : C.ink} transform={`translate(${cx * L} ${cy * L}) scale(${on}) translate(${-cx * L} ${-cy * L})`}>{h}</text>
            ) : null;
          })}
        </g>
      </svg>
      {marsAt !== undefined && t >= marsAt && (
        <Img src={staticFile('img/mars_pd.jpg')} style={{ position: 'absolute', left: 30 + mx * L - L * 0.06, top: 30 + my * L - L * 0.17, width: L * 0.12, height: L * 0.12,
          borderRadius: '50%', boxShadow: `4px 5px 0 ${C.shadow}`, border: `4px solid ${C.ink}`,
          transform: `translateY(${-(1 - easeOut(prog(t, marsAt, 0.25))) * 120}px)` }} />
      )}
    </Paper>
  );
};

/* ------------------------------------------------------------------ 1 · HOOK: half of India is cursed */
const Hook: React.FC<P> = ({ t, step }) => {
  const card = pop(t, T.half + 0.02, 0.3);
  return (
    <>
      <Slam t={t} step={step} text="HALF" t0={T.half} y={270} size={230} color={C.yellow} />
      <Shot src="img/wedding_cc.jpg" x={90} y={545} w={900} h={560} rot={-2} s={card} push={1 + 0.06 * prog(t, 0, 1.5)} step={step} seed={101} />
      {card > 0 && <Credit text={CR.wedding} x={60} y={1110} />}
      <Slam t={t} step={step} text="OF INDIA" t0={T.india} y={1140} size={150} />
    </>
  );
};
const Cursed: React.FC<P> = ({ t, step }) => (
  <>
    {/* the culprit, not the people: never stamp CURSED on real guests or a deity */}
    <Shot src="img/mars_pd.jpg" x={-30} y={-30} w={1140} h={1980} s={1} push={1.05 + 0.06 * prog(t, S.cursed, 1.2)} tone="red" border={false} step={step} seed={102} />
    <Stamp t={t} step={step} text="CURSED." t0={T.cursed} x={150} y={690} size={190} rot={-6} />
  </>
);
const Maths: React.FC<P> = ({ t, step }) => (
  <>
    <Typer t={t} step={step} text="BY MATHS." t0={T.by} cps={11} y={760} size={128} color={C.yellow} />
    <div style={{ position: 'absolute', top: 960, width: '100%', textAlign: 'center', fontFamily: FONT.serif, fontSize: 64, color: C.paper,
      opacity: 0.7 * prog(t, T.maths + 0.35, 0.3), letterSpacing: 6 }}>5 ÷ 12</div>
  </>
);

/* ------------------------------------------------------------------ 2 · MARS + THE CHART */
const Mars: React.FC<P> = ({ t, step }) => {
  const s = pop(t, T.mars + 0.02, 0.32);
  const r = 560;
  return (
    <>
      <Slam t={t} step={step} text="MARS" t0={T.mars} y={280} size={200} color={RED} />
      {s > 0 && (
        <div style={{ position: 'absolute', left: 540 - r / 2, top: 560, width: r, height: r, borderRadius: '50%', overflow: 'hidden',
          transform: `${boilT(step, 201, 0.8)} scale(${s}) rotate(${-8 + 10 * prog(t, S.mars, 1.2)}deg)`, boxShadow: `16px 18px 0 ${C.shadow}`, border: '12px solid #F7F4EE' }}>
          <Img src={staticFile('img/mars_pd.jpg')} style={{ width: '112%', height: '112%', margin: '-6%', objectFit: 'cover', filter: 'contrast(1.2) saturate(1.1)' }} />
          <div style={{ position: 'absolute', inset: 0, backgroundImage: 'radial-gradient(rgba(10,10,10,0.35) 1.3px, transparent 1.8px)', backgroundSize: '6px 6px', mixBlendMode: 'multiply' }} />
        </div>
      )}
      {s > 0 && <Credit text={CR.mars} x={160} y={1150} rot={0} />}
      <Slam t={t} step={step} text="SITS IN ONE OF…" t0={T.mars + 0.32} y={1200} size={96} />
    </>
  );
};
const KUNDLI_RED_5: Record<number, number> = Object.fromEntries(MANGLIK_HOUSES.map((h, i) => [h, T.five + 0.05 + i * 0.13]));
const Chart: React.FC<P> = ({ t, step }) => (
  <>
    {t < T.five ? (
      <Slam t={t} step={step} text="12 HOUSES" t0={T.twelve} y={262} size={118} color={C.yellow} />
    ) : (
      <Slam t={t} step={step} text={'5 COUNT AS "BAD"'} t0={T.five} y={262} size={104} color={RED} />
    )}
    <Kundli t={t} step={step} x={170} y={500} size={680} s={pop(t, S.chart + 0.02, 0.3)} drawAt={T.twelve - 0.05} numsAt={T.houses}
      red={KUNDLI_RED_5} marsAt={T.kundli} seed={211} />
    <Source t={t} step={step} text="MANGLIK RULE: MARS IN HOUSE 1, 4, 7, 8 OR 12 (SOME SCHOOLS ADD 2)" t0={T.five} t1={S.p42} />
  </>
);
const P42: React.FC<P> = ({ t, step }) => {
  const n = Math.round(42 * easeOut(prog(snap(t), T.p42, 0.55)));
  const people = 100;
  return (
    <>
      <div style={{ position: 'absolute', top: 300, width: '100%', textAlign: 'center', transform: `${boilT(step, 230, 0.8)} scale(${1.25 - 0.25 * easeOut(prog(t, T.p42, 0.1))})` }}>
        <span style={{ fontFamily: FONT.serif, fontSize: 250, color: C.yellow, lineHeight: 1, textShadow: `8px 10px 0 ${C.shadow}` }}>{n}%</span>
      </div>
      <div style={{ position: 'absolute', left: 250, top: 620, width: 580, display: 'flex', flexWrap: 'wrap', gap: 12 }}>
        {Array.from({ length: people }, (_, i) => {
          const on = i < n;
          return (
            <svg key={i} width={46} height={46} viewBox="0 0 20 20" style={{ transform: boilT(step, 400 + i, 0.35) }}>
              <circle cx={10} cy={6} r={4} fill={on ? RED : C.paper} />
              <path d="M 3 19 Q 3 11 10 11 Q 17 11 17 19 Z" fill={on ? RED : C.paper} />
            </svg>
          );
        })}
      </div>
      <Slam t={t} step={step} text="OF EVERYONE" t0={T.everyone} y={1250} size={92} t1={S.six} />
      <Source t={t} step={step} text="5 OF 12 HOUSES = 41.7% OF BIRTH CHARTS" t0={T.p42 + 0.2} t1={S.six} y={1400} />
    </>
  );
};
const KUNDLI_RED_6 = { ...Object.fromEntries(MANGLIK_HOUSES.map((h) => [h, 0])), 2: T.six + 0.05 } as Record<number, number>;
const Six: React.FC<P> = ({ t, step }) => {
  const split = easeOut(prog(t, T.half2 - 0.04, 0.14));
  return (
    <>
      <Slam t={t} step={step} text="SOME COUNT 6" t0={T.some} y={262} size={112} color={C.yellow} t1={T.half2 - 0.04} />
      <Kundli t={t} step={step} x={250} y={520} size={520} s={t < T.half2 - 0.04 ? 1 : 0} drawAt={-9} numsAt={-9} red={KUNDLI_RED_6} seed={241} />
      {split > 0 && (
        <>
          <div style={{ position: 'absolute', left: 0, top: 0, width: 540 * split, height: 1920, background: RED }} />
          <div style={{ position: 'absolute', left: 540, top: 0, width: 4, height: 1920 * split, background: C.paper, opacity: 0.8 }} />
          <div style={{ position: 'absolute', top: 640, width: '100%', textAlign: 'center', fontFamily: FONT.serif, fontSize: 300, color: C.paper, lineHeight: 1,
            textShadow: `10px 12px 0 ${C.shadow}`, transform: `${boilT(step, 250, 0.8)} scale(${1.3 - 0.3 * split})` }}>50%</div>
          <Slam t={t} step={step} text="HALF." t0={T.half2} y={1020} size={150} />
        </>
      )}
      <Source t={t} step={step} text="6 OF 12 HOUSES = 50%" t0={T.half2 + 0.1} t1={S.fix} />
    </>
  );
};

/* ------------------------------------------------------------------ 3 · THE FIX: marry a tree */
const Fix: React.FC<P> = ({ t, step }) => (
  <>
    <Paper x={130} y={640} w={820} h={300} rot={-1.5} s={pop(t, S.fix + 0.02, 0.25)} step={step} seed={301} color={C.paper}>
      <Typer t={t} step={step} text="THE FIX?" t0={T.fix - 0.12} cps={14} y={88} w={820} size={112} color={C.ink} />
    </Paper>
    <Slam t={t} step={step} text="MARRY A…" t0={T.marry} y={1010} size={120} color={C.yellow} />
  </>
);
const Tree: React.FC<P> = ({ t, step }) => {
  const s = pop(t, T.tree, 0.28);
  // a real marigold garland (CC0 photo, Vision cut-out) drops onto the frame and swings to rest:
  // it hangs OVER the photo border, so the orange flowers separate from the orange trunk (photo sandwich depth)
  const u = Math.max(0, t - (T.tree + 0.12));
  const drop = t < T.tree + 0.12 ? -1 : -Math.exp(-7 * u) * Math.cos(9 * u) * (u < 0.35 ? 1 : 0.25);
  const swing = 7 * Math.exp(-2.6 * u) * Math.sin(8.5 * u);
  return (
    <>
      <Slam t={t} step={step} text="TREE." t0={T.tree} y={262} size={170} color={C.yellow} />
      <Shot src="img/peepal_cc.jpg" x={110} y={500} w={860} h={860} rot={2} s={s} push={1.04 + 0.05 * prog(t, S.tree, 1.2)} tone="warm" step={step} seed={311} />
      {t >= T.tree + 0.12 && (
        <Img src={staticFile('img/garland_cc0.png')} style={{ position: 'absolute', left: 500, top: 410 + 440 * drop, width: 262, height: 967,
          transformOrigin: '40% 0%', transform: `${boilT(step, 313, 0.8)} rotate(${-3 + swing}deg)`,
          filter: `saturate(0.92) contrast(1.08) drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff) drop-shadow(14px 16px 0 ${C.shadow})` }} />
      )}
      {s > 0 && <Credit text={CR.peepal} x={70} y={1360} />}
      <Source t={t} step={step} text="RITUAL: VRIKSHA / KUMBH VIVAH · 'MARRY' A TREE OR A CLAY POT FIRST" t0={T.first} t1={S.court} y={1395} />
    </>
  );
};

/* ------------------------------------------------------------------ 4 · CASE FILE: REC / HUD */
const Track: React.FC<{ t: number; t0: number; x: number; y: number; w: number; h: number; label: string; color?: string; step: number }> = ({ t, t0, x, y, w, h, label, color = C.yellow, step }) => {
  if (t < t0) return null;
  const k = easeOut(prog(t, t0, 0.22));
  const pad = (1 - k) * 90;
  const L = 34;
  const X = x - pad, Y = y - pad, W = w + 2 * pad, H = h + 2 * pad;
  const jit = (1 - k) * 6 * Math.sin(step * 3.1);
  const corner = (cx: number, cy: number, sx: number, sy: number) => `M ${cx} ${cy + sy * L} L ${cx} ${cy} L ${cx + sx * L} ${cy}`;
  return (
    <svg width={1080} height={1920} style={{ position: 'absolute', left: jit, top: 0, overflow: 'visible' }}>
      <g stroke={color} strokeWidth={6} fill="none">
        <path d={corner(X, Y, 1, 1)} /><path d={corner(X + W, Y, -1, 1)} /><path d={corner(X, Y + H, 1, -1)} /><path d={corner(X + W, Y + H, -1, -1)} />
      </g>
      {k > 0.6 && <rect x={X} y={Y} width={W} height={H} fill={color} opacity={0.14} />}
      {k > 0.6 && (
        <g>
          <rect x={X} y={Y - 44} width={label.length * 17 + 28} height={38} fill={color} />
          <text x={X + 14} y={Y - 16} fontFamily={MONO} fontWeight={700} fontSize={26} fill={C.ink}>{label}</text>
        </g>
      )}
    </svg>
  );
};
const LH = 50; // one row of the case file
const REC = { x: 50, y: 450, w: 980, h: 960 }, DOC = { x: 90, y: 110, pad: 40, padX: 40 };
const rowY = (k: number) => REC.y + DOC.y + DOC.pad + k * LH; // screen y of case-file row k (doc settled)
const docLine = (txt: string, show: boolean, key: number, extra?: React.CSSProperties) => (
  <div key={key} style={{ fontFamily: MONO, fontWeight: 700, fontSize: 31, color: C.ink, letterSpacing: 0.3, lineHeight: `${LH}px`, height: LH, whiteSpace: 'nowrap', opacity: show ? 1 : 0, ...extra }}>{txt}</div>
);
const Redact: React.FC<{ w: number }> = ({ w }) => <div style={{ height: 24, width: w, background: C.ink, margin: `${(LH - 24) / 2}px 0`, opacity: 0.85 }} />;
const CaseFile: React.FC<P> = ({ t, step }) => {
  const on = pop(t, S.court + 0.02, 0.3);
  const doc = easeOut(prog(t, T.high - 0.1, 0.35));
  const rec = Math.floor(snap(t) * 1.5) % 2 === 0;
  const secs = Math.floor((snap(t) - S.court) * 10) / 10;
  return (
    <>
      <Slam t={t} step={step} text="2023" t0={T.y2023 - 0.05} y={262} size={120} color={C.yellow} t1={T.astrologers} />
      <Slam t={t} step={step} text="A COURT. A KUNDLI." t0={T.astrologers} y={262} size={100} color={C.yellow} t1={S.manglik} />
      <Slam t={t} step={step} text="MANGLIK?" t0={S.manglik + 0.05} y={262} size={130} color={RED} />
      {on > 0 && (
        <div style={{ position: 'absolute', left: REC.x, top: REC.y, width: REC.w, height: REC.h, borderRadius: 34, overflow: 'hidden', background: '#0c1630',
          transform: `scale(${on})`, boxShadow: `14px 16px 0 ${C.shadow}`, border: '10px solid #1b2a52' }}>
          <div style={{ position: 'absolute', inset: 0, backgroundImage: `linear-gradient(rgba(43,89,195,0.22) 2px, transparent 2px), linear-gradient(90deg, rgba(43,89,195,0.22) 2px, transparent 2px)`, backgroundSize: '60px 60px' }} />
          {/* the case file: our summary card, not a facsimile of the order */}
          <div style={{ position: 'absolute', left: DOC.x, top: DOC.y + (1 - doc) * 700, width: 800, height: 920, transform: `rotate(${-0.8 + 0.4 * Math.sin(t * 0.8)}deg)`,
            background: C.paper, backgroundImage: `url(${staticFile('img/paper.jpg')})`, backgroundBlendMode: 'multiply', backgroundSize: '512px', padding: `${DOC.pad}px ${DOC.padX}px`,
            boxShadow: `12px 14px 0 rgba(0,0,0,0.5)` }}>
            {docLine('CASE FILE · KNOCK-ON SUMMARY', true, 0, { fontSize: 24, opacity: 0.6 })}
            {docLine('ALLAHABAD HIGH COURT · 23 MAY 2023', t >= T.high, 1)}
            {docLine('BAIL HEARING (LUCKNOW BENCH)', t >= T.court + 0.1, 2, { fontSize: 26, opacity: t >= T.court + 0.1 ? 0.7 : 0 })}
            <Redact w={640} /><Redact w={520} />
            {docLine('REFERRED TO: HEAD, ASTROLOGY DEPT.,', t >= T.university, 5)}
            {docLine('LUCKNOW UNIVERSITY', t >= T.university + 0.15, 6)}
            {docLine("TASK: CHECK THE WOMAN'S KUNDLI", t >= T.woman, 7)}
            <Redact w={600} />
            {docLine("ACCUSED: CAN'T MARRY HER, SHE IS", t >= T.couldnt, 9)}
            {docLine('MANGLIK', t >= T.manglik, 10, { fontSize: 46, color: RED })}
            <Redact w={420} /><Redact w={560} />
          </div>
          <Scan t={t} />
          <div style={{ position: 'absolute', left: 36, top: 26, fontFamily: MONO, fontWeight: 700, fontSize: 34, color: C.paper, letterSpacing: 2 }}>
            <span style={{ color: RED, opacity: rec ? 1 : 0.15 }}>●</span> REC
          </div>
          <div style={{ position: 'absolute', right: 36, top: 26, fontFamily: MONO, fontWeight: 700, fontSize: 30, color: C.paper, letterSpacing: 2 }}>
            CASE 00:{String(Math.floor(secs)).padStart(2, '0')}.{Math.floor((secs % 1) * 10)}
          </div>
          <div style={{ position: 'absolute', left: 36, bottom: 24, fontFamily: MONO, fontWeight: 700, fontSize: 22, color: C.paper, opacity: 0.6, letterSpacing: 2 }}>ZOOM 1.0x · ISO 800</div>
        </div>
      )}
      {/* rows: 0 header · 1 court · 2 bail · 3–4 redacted · 5–6 referral · 7 task · 8 redacted · 9 accused · 10 MANGLIK */}
      <Track t={t} t0={T.astrologers} x={REC.x + DOC.x + DOC.padX - 12} y={rowY(5) - 4} w={700} h={2 * LH + 8} label="TARGET 01 · ASTROLOGY DEPT." step={step} />
      <Track t={t} t0={T.manglik + 0.05} x={REC.x + DOC.x + DOC.padX - 12} y={rowY(10) - 4} w={230} h={LH + 8} label="MANGLIK?" color={RED} step={step} />
      <Source t={t} step={step} text="ALLAHABAD HC ORDER, 23 MAY 2023 · VIA PTI / THEPRINT" t0={T.high + 0.2} t1={S.supreme} y={1430} />
    </>
  );
};
const Supreme: React.FC<P> = ({ t, step }) => {
  const s = pop(t, S.supreme + 0.02, 0.25);
  return (
    <>
      <Slam t={t} step={step} text="SUPREME COURT" t0={T.supreme} y={262} size={118} />
      <Shot src="img/supremecourt_cc.jpg" x={70} y={520} w={940} h={620} rot={-1.5} s={s} push={1.05 + 0.08 * prog(t, S.supreme, 1.6)} step={step} seed={411}>
        <Scan t={t} opacity={0.7} />
      </Shot>
      {s > 0 && <Credit text={CR.court} x={42} y={1140} />}
      <Stamp t={t} step={step} text="STAYED" sub="SUPREME COURT · 3 JUN 2023" t0={T.stayed} x={240} y={690} size={170} rot={-9} />
      <Source t={t} step={step} text="SC STAY, 3 JUN 2023 · VIA PTI / ANI" t0={T.stayed + 0.2} t1={S.pune} y={1250} />
    </>
  );
};

/* ------------------------------------------------------------------ 5 · THE PUNE TEST: 200 charts vs a coin */
const TILE = 40, GAP = 6, COLS = 20;
const Tile: React.FC<{ x: number; y: number; c?: string; step: number; i: number }> = ({ x, y, c = C.paper, step, i }) => (
  <svg width={TILE} height={TILE} viewBox="0 0 10 10" style={{ position: 'absolute', left: x, top: y, transform: boilT(step, 600 + i, 0.3) }}>
    <rect x={0.4} y={0.4} width={9.2} height={9.2} fill={c} stroke={C.ink} strokeWidth={0.8} />
    <path d="M 0.4 0.4 L 9.6 9.6 M 9.6 0.4 L 0.4 9.6 M 5 0.4 L 9.6 5 L 5 9.6 L 0.4 5 Z" stroke={C.ink} strokeWidth={0.6} fill="none" />
  </svg>
);
const Charts: React.FC<P> = ({ t, step }) => {
  const sort = easeInOut(prog(t, S.sort + 0.05, 0.6));
  return (
    <>
      {t < S.sort ? (
        t < T.c200 - 0.05
          ? <Slam t={t} step={step} text="PUNE. A TEST." t0={T.pune} y={262} size={118} color={C.yellow} />
          : <Slam t={t} step={step} text="200 CHARTS" t0={T.c200} y={262} size={130} color={C.yellow} />
      ) : null}
      {t < T.c200 + 0.1 && (
        <Paper x={120} y={560} w={840} h={520} rot={-1.2} s={pop(t, S.pune + 0.05, 0.28) * (1 - easeIn(prog(t, T.c200 - 0.1, 0.2)))} step={step} seed={551}>
          <div style={{ position: 'absolute', inset: 0, padding: '46px 50px', fontFamily: MONO, fontWeight: 700, fontSize: 38, lineHeight: 1.45, color: C.ink }}>
            <div style={{ fontFamily: FONT.head, fontSize: 64, letterSpacing: 2, marginBottom: 18 }}>THE CHALLENGE</div>
            <div style={{ opacity: t >= T.astrologers2 ? 1 : 0 }}>→ ASTROLOGERS GET BIRTH CHARTS</div>
            <div style={{ opacity: t >= T.sortw ? 1 : 0 }}>→ SORT EACH ONE INTO</div>
            <div style={{ opacity: t >= T.sortw + 0.15 ? 1 : 0 }}>&nbsp;&nbsp;ONE OF TWO GROUPS</div>
          </div>
        </Paper>
      )}
      {Array.from({ length: 200 }, (_, i) => {
        const appear = T.c200 - 0.05 + rand(i * 1.7) * 0.55;
        if (t < appear) return null;
        const k = easeOut(prog(t, appear, 0.2));
        const gx = 70 + (i % COLS) * (TILE + GAP), gy = 600 + Math.floor(i / COLS) * (TILE + GAP);
        const sx = (rand(i * 3.3) - 0.5) * 1400, sy = (rand(i * 5.1) - 0.5) * 900;
        // sorted: first 100 = bright students (left), last 100 = intellectual disability (right), 10×10 each
        const j = i % 100;
        const tx = (i < 100 ? 70 : 590) + (j % 10) * (TILE + GAP), ty = 640 + Math.floor(j / 10) * (TILE + GAP);
        const x = gx + sx * (1 - k) + (tx - gx) * sort, y = gy + sy * (1 - k) + (ty - gy) * sort;
        return <Tile key={i} x={x} y={y} step={step} i={i} />;
      })}
      {sort > 0.2 && t < S.coin + 0.4 && (
        <>
          <Slam t={t} step={step} text={'BRIGHT\nSTUDENTS'} t0={T.bright} x={70} w={460} y={470} size={62} />
          <Slam t={t} step={step} text={'INTELLECTUAL\nDISABILITY'} t0={T.intellectual} x={590} w={460} y={470} size={62} />
        </>
      )}
      <Source t={t} step={step} text="NARLIKAR ET AL., CURRENT SCIENCE 96:641 (2009)" t0={T.c200 + 0.3} t1={S.yet} y={1430} />
    </>
  );
};
const Coin: React.FC<P> = ({ t, step }) => {
  const flip = prog(t, T.coin - 0.25, 0.9);
  const ang = flip * Math.PI * 7;
  const sy = Math.abs(Math.cos(ang));
  const up = Math.sin(flip * Math.PI) * 230;
  const heads = Math.cos(ang) >= 0;
  const bars = easeOut(prog(snap(t), T.toss + 0.1, 0.5));
  return (
    <>
      <Slam t={t} step={step} text="NO BETTER THAN" t0={T.no} y={262} size={104} t1={T.coin} />
      <Slam t={t} step={step} text="A COIN TOSS" t0={T.coin} y={262} size={130} color={C.yellow} />
      <div style={{ position: 'absolute', left: 540 - 150, top: 560 - up * 0.6, width: 300, height: 300, transform: `scaleY(${Math.max(0.06, sy)})` }}>
        <div style={{ width: 300, height: 300, borderRadius: '50%', background: heads ? GOLD : '#D9962A', border: `12px solid ${C.ink}`, boxShadow: `10px 12px 0 ${C.shadow}`,
          display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT.head, fontSize: 120, color: C.ink }}>{heads ? '♂' : '?'}</div>
      </div>
      {bars > 0 && (
        <div style={{ position: 'absolute', left: 110, top: 960, width: 860 }}>
          {([['27 ASTROLOGERS (AVERAGE)', 17.25, RED], ['A COIN TOSS', 20, C.yellow]] as [string, number, string][]).map(([label, v, col], i) => (
            <div key={i} style={{ marginBottom: 34 }}>
              <div style={{ fontFamily: FONT.sans, fontWeight: 800, fontSize: 30, color: C.paper, letterSpacing: 2, marginBottom: 8 }}>{label}</div>
              <div style={{ position: 'relative', height: 64, background: 'rgba(242,237,228,0.15)', border: `4px solid ${C.paper}` }}>
                <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${(v / 40) * 100 * bars}%`, background: col }} />
                <div style={{ position: 'absolute', right: 14, top: 6, fontFamily: FONT.serif, fontSize: 40, color: C.paper }}>{(v * Math.min(1, bars * 1.05)).toFixed(v % 1 ? 2 : 0)} / 40</div>
              </div>
            </div>
          ))}
        </div>
      )}
      <Source t={t} step={step} text="27 ASTROLOGERS · 40 CHARTS EACH · CHANCE = 20 RIGHT" t0={T.toss + 0.3} t1={S.yet} y={1400} />
    </>
  );
};

/* ------------------------------------------------------------------ 6 · YET: 52 lakh weddings, squeezed onto the dates */
const Weddings: React.FC<P> = ({ t, step }) => {
  const n = Math.round(52 * easeOut(prog(snap(t), T.l52, 0.6)));
  const card = pop(t, T.l52 + 0.08, 0.3);
  return (
    <>
      {t < S.weddings && <div style={{ position: 'absolute', inset: 0, background: '#05070f' }} />}
      <Slam t={t} step={step} text="YET" t0={T.yet} y={760} size={240} t1={S.weddings} />
      {t >= S.weddings && (
        <>
          <div style={{ position: 'absolute', top: 262, width: '100%', textAlign: 'center', transform: `${boilT(step, 701, 0.8)} scale(${1.25 - 0.25 * easeOut(prog(t, T.l52, 0.1))})` }}>
            <span style={{ fontFamily: FONT.serif, fontSize: 190, color: C.yellow, lineHeight: 1, textShadow: `8px 10px 0 ${C.shadow}` }}>{n} LAKH</span>
          </div>
          <Shot src="img/wedding_cc.jpg" x={90} y={545} w={900} h={560} rot={1.5} s={card} push={1.1 + 0.06 * prog(t, S.weddings, 1.5)} pos="50% 45%" tone="warm" step={step} seed={711}>
            <Scan t={t} opacity={0.5} />
          </Shot>
          {card > 0 && <Credit text={CR.wedding} x={60} y={1110} />}
          <Slam t={t} step={step} text="WEDDINGS" t0={T.weddings} y={1140} size={160} />
          <Source t={t} step={step} text="CAIT ESTIMATE · 21 NOV – 15 DEC 2026" t0={T.l52 + 0.3} t1={S.squeeze} y={1340} />
        </>
      )}
    </>
  );
};
const Squeeze: React.FC<P> = ({ t, step }) => {
  const N = 120;
  const neckY = 1080, topY = 560;
  const wallX = (y: number) => kf(y, [[topY, 420], [neckY, 52]], (p) => p); // half-width of the funnel at height y
  const orbit = prog(t, T.planets - 0.1, 1.2);
  return (
    <>
      <Slam t={t} step={step} text="SQUEEZED ONTO" t0={T.squeeze} y={262} size={110} t1={T.planets - 0.05} />
      <Slam t={t} step={step} text="THE PLANETS' DATES" t0={T.planets - 0.05} y={262} size={104} color={C.yellow} />
      <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0 }}>
        <path d={`M ${540 - 440} ${topY - 20} L ${540 - 52} ${neckY} L ${540 - 52} ${neckY + 120} M ${540 + 440} ${topY - 20} L ${540 + 52} ${neckY} L ${540 + 52} ${neckY + 120}`}
          stroke={C.paper} strokeWidth={12} fill="none" strokeLinecap="round" transform={`translate(0 0)`} />
        {Array.from({ length: N }, (_, i) => {
          const t0 = S.squeeze + (i / N) * 1.4;
          if (t < t0) return null;
          const fall = easeIn(prog(t, t0, 0.55));
          const pileRow = Math.floor(i / 9), pileCol = i % 9;
          // most rings pile up above the neck; every 12th slips through
          const through = i % 12 === 0;
          const restY = through ? neckY + 220 : neckY - 30 - pileRow * 34;
          const y = topY - 80 + (restY - topY + 80) * fall;
          const hw = Math.max(40, wallX(Math.min(y, neckY)) - 30);
          const x0 = 540 + (rand(i * 2.1) - 0.5) * 760;
          const xr = through ? 540 : 540 + (pileCol - 4) * Math.min(64, (hw * 2) / 9);
          const x = Math.max(540 - hw, Math.min(540 + hw, x0 + (xr - x0) * fall));
          return <circle key={i} cx={x} cy={y} r={15} fill="none" stroke={i % 3 ? GOLD : C.yellow} strokeWidth={6} />;
        })}
        {orbit > 0 && [0, 1, 2].map((k) => {
          const a = orbit * Math.PI * 2 + (k * Math.PI * 2) / 3;
          const cx = 540 + Math.cos(a) * 170, cy = neckY + 60 + Math.sin(a) * 60;
          return <circle key={k} cx={cx} cy={cy} r={k === 0 ? 26 : 18} fill={[RED, C.yellow, '#9FB4FF'][k]} stroke={C.ink} strokeWidth={5} />;
        })}
      </svg>
      <div style={{ position: 'absolute', left: 540 - 170, top: neckY + 150, width: 340, textAlign: 'center', fontFamily: FONT.sans, fontWeight: 800, fontSize: 30,
        letterSpacing: 3, color: C.ink, background: C.yellow, padding: '6px 0', opacity: prog(t, T.planets, 0.2), transform: `${boilT(step, 733, 0.5)} rotate(-1deg)` }}>MUHURAT DATES</div>
      <Source t={t} step={step} text="BW EVERYTHING EXPERIENTIAL, NOV 2026: VENUES RUN SHORT ON MUHURAT DATES" t0={T.squeeze + 0.3} t1={S.verdict} y={1360} />
    </>
  );
};

/* ------------------------------------------------------------------ 7 · VERDICT (host lands it) */
const Verdict: React.FC<P> = ({ t, step }) => {
  const card = pop(t, T.mars2 - 0.12, 0.28);
  const w = (t0: number) => (t >= t0 ? easeOut(prog(t, t0, 0.12)) : 0);
  return (
    <>
      <Stamp t={t} step={step} text="VERDICT" t0={T.verdict} x={330} y={300} size={110} rot={-4} color={C.ink} />
      <Paper x={70} y={560} w={940} h={420} rot={-1} s={card} step={step} seed={801} color={C.paper}>
        <div style={{ position: 'absolute', inset: 0, padding: '50px 40px', textAlign: 'center', fontFamily: FONT.head, fontSize: 104, lineHeight: 1.05, color: C.ink }}>
          {([['MARS', T.mars2], ["CAN'T", T.mars2 + 0.3], ['RUIN', T.ruin], ['A', T.ruin + 0.15], ['MARRIAGE.', T.marriage]] as [string, number][]).map(([wd, t0], i) => (
            <span key={i} style={{ display: 'inline-block', margin: '0 12px', opacity: w(t0), transform: `scale(${1.25 - 0.25 * w(t0)})`, color: wd === 'MARS' ? RED : C.ink }}>{wd}</span>
          ))}
        </div>
      </Paper>
    </>
  );
};
const Cancel: React.FC<P> = ({ t, step }) => (
  <>
    <Shot src="img/phere_cc.jpg" x={-30} y={-30} w={1140} h={1980} s={1} push={2.3 + 0.08 * prog(t, S.cancel, 1.4)} pos="50% 100%" origin="50% 100%" tone="red" border={false} step={step} seed={811} />
    <Slam t={t} step={step} text="IT CAN STILL" t0={T.it} y={420} size={120} />
    <Stamp t={t} step={step} text={'CANCEL\nONE.'} t0={T.cancel} x={190} y={620} size={190} rot={-7} />
    {t >= T.it && <Credit text={CR.phere} x={40} y={1500} />}
  </>
);

/* ------------------------------------------------------------------ 8 · OUTRO + the question */
const Outro: React.FC<P> = ({ t, step }) => {
  const n = 7;
  return (
    <>
      <Slam t={t} step={step} text="THE KNOCK-ON" t0={T.knockon - 0.05} y={300} size={150} color={C.yellow} t1={S.question} />
      <Slam t={t} step={step} text="EFFECT" t0={T.knockon + 0.3} y={460} size={150} t1={S.question} />
      {t < S.question && (
        <div style={{ position: 'absolute', top: 760, left: 0, width: '100%', display: 'flex', justifyContent: 'center', gap: 40 }}>
          {Array.from({ length: n }, (_, i) => {
            const fall = clamp(kf(t, [[T.thats + 0.1 + i * 0.07, 0], [T.thats + 0.36 + i * 0.07, 1]], easeIn));
            return <Domino key={i} n={(i % 6) + 1} w={70} fall={fall} active={i === n - 1} step={step} seed={900 + i} />;
          })}
        </div>
      )}
    </>
  );
};
const Question: React.FC<P> = ({ t, step }) => {
  const card = pop(t, S.question + 0.02, 0.3);
  const yes = pop(t, T.kundli2, 0.25), no = pop(t, T.rejected + 0.1, 0.25);
  return (
    <>
      <Paper x={70} y={360} w={940} h={600} rot={-1.2} s={card} step={step} seed={951} color={C.paper}>
        <div style={{ position: 'absolute', inset: 0, padding: '56px 50px', textAlign: 'center', fontFamily: FONT.head, fontSize: 96, lineHeight: 1.08, color: C.ink }}>
          WOULD YOU MARRY SOMEONE YOUR <span style={{ color: RED }}>KUNDLI</span> REJECTED?
        </div>
      </Paper>
      {[['YES', yes, 300, '#7BD389'], ['NO', no, 620, RED]].map(([label, s, x, col]) => (
        <div key={label as string} style={{ position: 'absolute', left: x as number, top: 1010, width: 200, height: 120, transform: `${boilT(step, 970 + (x as number), 0.8)} scale(${s})`,
          background: col as string, border: `8px solid ${C.ink}`, borderRadius: 18, boxShadow: `9px 10px 0 ${C.shadow}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
          fontFamily: FONT.head, fontSize: 76, color: C.ink }}>{label as string}</div>
      ))}
      <div style={{ position: 'absolute', right: 60, top: 1210, fontFamily: FONT.sans, fontWeight: 800, fontSize: 24, letterSpacing: 2.5, color: 'rgba(242,237,228,0.85)',
        textAlign: 'right', opacity: prog(t, T.rejected + 0.4, 0.4) }}>SOURCES + FULL CONTEXT<br />IN THE DESCRIPTION</div>
    </>
  );
};

/* ------------------------------------------------------------------ router */
export const ScenesEp03: React.FC<P> = ({ t, step }) => (
  <>
    {inS(t, S.hook, S.cursed) && <Hook t={t} step={step} />}
    {inS(t, S.cursed, S.maths) && <Cursed t={t} step={step} />}
    {inS(t, S.maths, S.mars) && <Maths t={t} step={step} />}
    {inS(t, S.mars, S.chart) && <Mars t={t} step={step} />}
    {inS(t, S.chart, S.p42) && <Chart t={t} step={step} />}
    {inS(t, S.p42, S.six) && <P42 t={t} step={step} />}
    {inS(t, S.six, S.fix) && <Six t={t} step={step} />}
    {inS(t, S.fix, S.tree) && <Fix t={t} step={step} />}
    {inS(t, S.tree, S.court) && <Tree t={t} step={step} />}
    {inS(t, S.court, S.supreme) && <CaseFile t={t} step={step} />}
    {inS(t, S.supreme, S.pune) && <Supreme t={t} step={step} />}
    {inS(t, S.pune, S.coin) && <Charts t={t} step={step} />}
    {inS(t, S.coin, S.yet) && <Coin t={t} step={step} />}
    {inS(t, S.yet, S.squeeze) && <Weddings t={t} step={step} />}
    {inS(t, S.squeeze, S.verdict) && <Squeeze t={t} step={step} />}
    {inS(t, S.verdict, S.cancel) && <Verdict t={t} step={step} />}
    {inS(t, S.cancel, S.outro) && <Cancel t={t} step={step} />}
    {inS(t, S.outro, S.question) && <Outro t={t} step={step} />}
    {t >= S.question && <Question t={t} step={step} />}
  </>
);
