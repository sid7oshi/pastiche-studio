import React from 'react';
import { Img, staticFile } from 'remotion';
import env from './envelope.json';
import { C, kf, clamp, prog, boil } from './lib';
import { FPS, WORDS, T, S } from './timing';

const ENV = env as number[];
const envAtOf = (E: number[]) => (t: number) => E[clamp(Math.round(t * FPS), 0, E.length - 1)] ?? 0;

export type Expr = 'neutral' | 'aha' | 'doubt' | 'thinking' | 'smile';
const exprAt = (t: number): Expr => {
  if (t >= T.chatgpt && t < T.chatgpt + 0.75) return 'aha';
  if (t >= S.fake && t < T.knock - 0.2) return 'doubt';
  if (t >= S.verdict && t < T.mostly) return 'thinking';
  if (t >= T.mostly) return 'smile';
  return 'neutral';
};

/** Mouth shapes after the host model sheet's phoneme chart (A/E · I · O · M,B,P · smile). */
const mouthFor = (t: number, ex: Expr, a: number, words: { w: string; s: number; e: number }[]) => {
  const word = words.find((w) => t >= w.s && t < w.e);
  if (!word || a < 0.14) {
    if (ex === 'smile') return 'smile';
    if (ex === 'doubt') return 'slant';
    if (ex === 'aha') return 'O';
    return 'closed';
  }
  const letters = word.w.toLowerCase().replace(/[^a-z]/g, '');
  const vowels = letters.replace(/[^aeiou]/g, '') || 'a';
  const pr = (t - word.s) / Math.max(0.05, word.e - word.s);
  const v = vowels[Math.min(vowels.length - 1, Math.floor(pr * vowels.length))];
  if (/^[mbp]/.test(letters) && pr < 0.18) return 'closed';
  if (v === 'o' || v === 'u') return a > 0.5 ? 'O' : 'o';
  if (v === 'i') return 'I';
  return a > 0.55 ? 'A' : 'E';
};

const Mouth: React.FC<{ shape: string }> = ({ shape }) => {
  // drawn in head-image pixels around the original mouth position (337, 489)
  const ink = C.ink;
  switch (shape) {
    case 'smile':
      return <path d="M -24 -3 Q 0 10 24 -5" stroke={ink} strokeWidth={6} fill="none" strokeLinecap="round" />;
    case 'slant':
      return <path d="M -20 4 Q 2 -2 22 -7" stroke={ink} strokeWidth={6} fill="none" strokeLinecap="round" />;
    case 'O':
      return <ellipse cx={0} cy={2} rx={11} ry={14} fill={ink} />;
    case 'o':
      return <ellipse cx={0} cy={1} rx={10} ry={9} fill={ink} />;
    case 'I':
      return <path d="M -22 -2 Q 0 8 22 -2 Q 0 2 -22 -2 Z" stroke={ink} strokeWidth={5} fill={ink} strokeLinejoin="round" />;
    case 'A':
      return (
        <g>
          <path d="M -22 -4 Q 0 -8 22 -4 Q 16 22 0 22 Q -16 22 -22 -4 Z" fill={ink} />
          <path d="M -15 -3 Q 0 -6 15 -3 L 14 2 Q 0 0 -14 2 Z" fill="#f4f4f2" />
        </g>
      );
    case 'E':
      return <path d="M -21 -3 Q 0 -6 21 -3 Q 14 12 0 12 Q -14 12 -21 -3 Z" fill={ink} />;
    default:
      return <path d="M -20 2 Q 0 -7 20 3" stroke={ink} strokeWidth={6} fill="none" strokeLinecap="round" />;
  }
};

/** Host placement per scene: [time, x, y, scale]. He stands on the bottom edge of the frame (bleeds off it), so his
 *  face sits inside the 3:4 stage and his mouth stays clear of captions and sources. Hidden when y >= 1915.
 *  Mouth on screen = (x + 337·s, y + 489·s). */
export const HOOK: [number, number, number] = [652, 1006, 0.72]; // bottom-right, mouth ≈ (895, 1358)
export const BIG: [number, number, number] = [207, 700, 0.95]; // centre for "Sounds fake?", mouth ≈ (527, 1165)
export const OUT: [number, number, number] = [-10, 1290, 0.5]; // bottom-left, mouth ≈ (158, 1535)
const PLACES: Place[] = [
  [0, HOOK[0], 1940, HOOK[2]], [0.1, HOOK[0], 1940, HOOK[2]], [0.5, ...HOOK], [S.fake - 0.01, ...HOOK],
  [S.fake, ...BIG], [T.knock - 0.25, ...BIG], [T.knock + 0.25, BIG[0], 1940, BIG[2]],
  [S.verdict - 0.01, HOOK[0], 1940, HOOK[2]], [S.verdict + 0.35, ...HOOK], [S.outro - 0.01, ...HOOK],
  [S.outro, OUT[0], 1940, OUT[2]], [S.outro + 0.4, ...OUT],
];

export type Place = [number, number, number, number];
/** Generic host rig: placement keys, expression track, VO envelope + words drive the mouth. */
export const HostRig: React.FC<{
  t: number; step: number; places: Place[]; exprAt: (t: number) => Expr; env: number[]; words: { w: string; s: number; e: number }[];
  hidden?: (t: number) => boolean; sweat?: (t: number) => number; nodAt?: number; leanUntil?: number;
}> = ({ t, step, places, exprAt: exAt, env: E, words, hidden, sweat: sweatAt, nodAt, leanUntil = 0 }) => {
  const x = kf(t, places.map(([tt, xx]) => [tt, xx]));
  const y = kf(t, places.map(([tt, , yy]) => [tt, yy]));
  const s = kf(t, places.map(([tt, , , ss]) => [tt, ss]));
  if (y >= 1915 || hidden?.(t)) return null;
  const ex = exAt(t);
  const a = envAtOf(E)(t);
  const b = boil(step, 11, 1.2);
  const tilt = { neutral: 0, aha: -2, doubt: -6, thinking: 4, smile: 1.5 }[ex] + (t < leanUntil ? -4 : 0);
  const nod = nodAt !== undefined && t >= nodAt && t < nodAt + 0.5 ? Math.sin(prog(t, nodAt, 0.5) * Math.PI * 2) * 3 : 0;
  const headRot = tilt + nod + Math.sin(t * 1.9) * 1.2 + a * 1.8 + b.r * 1.5;
  const headY = -a * 5 + Math.sin(t * 2.3) * 1.5;
  const breathe = 1 + Math.sin(t * 2.1) * 0.004;
  const sweat = sweatAt ? sweatAt(t) : -1;
  const outline = 'drop-shadow(5px 0 0 #fff) drop-shadow(-5px 0 0 #fff) drop-shadow(0 5px 0 #fff) drop-shadow(0 -5px 0 #fff)';
  return (
    <div style={{ position: 'absolute', left: x + b.x, top: y + b.y, width: 720, height: 1283, transform: `scale(${s})`,
      transformOrigin: '0 0', filter: `${outline} drop-shadow(14px 16px 0 ${C.shadow})` }}>
      <Img src={staticFile('img/host_body.png')} style={{ position: 'absolute', left: 0, top: 0, width: 720, height: 1283,
        transform: `scaleY(${breathe})`, transformOrigin: '50% 100%' }} />
      <div style={{ position: 'absolute', left: 0, top: 0, width: 720, height: 670, transformOrigin: '350px 640px',
        transform: `translateY(${headY}px) rotate(${headRot}deg)` }}>
        <Img src={staticFile('img/host_head.png')} style={{ position: 'absolute', left: 0, top: 0, width: 720, height: 670 }} />
        <svg width={720} height={670} style={{ position: 'absolute', left: 0, top: 0 }}>
          <g transform="translate(337 489)"><Mouth shape={mouthFor(t, ex, a, words)} /></g>
          {sweat >= 0 && (
            <path transform={`translate(470 ${330 + sweat * 40})`} d="M 0 0 Q 13 20 0 30 Q -13 20 0 0 Z" fill="#cfe3ff" stroke={C.ink} strokeWidth={4} opacity={1 - sweat * 0.3} />
          )}
        </svg>
      </div>
    </div>
  );
};

export const Host: React.FC<{ t: number; step: number }> = ({ t, step }) => (
  <HostRig t={t} step={step} places={PLACES} exprAt={exprAt} env={ENV} words={WORDS} nodAt={T.mostly} leanUntil={S.fake}
    hidden={(tt) => tt > T.knock + 0.25 && tt < S.verdict}
    sweat={(tt) => (tt >= T.costlier - 0.1 && tt < T.mostly ? prog(tt, T.costlier - 0.1, 0.7) : -1)} />
);
