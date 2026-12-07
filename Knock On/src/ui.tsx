import React from 'react';
import { staticFile } from 'remotion';
import { C, pop, prog, clamp, boilT, easeOut, kf, easeIn, snap } from './lib';
import { WORDS, TIPS, S } from './timing';

export type P = { t: number; step: number };

export const FONT = {
  head: 'Anton, Impact, sans-serif',
  serif: 'Prata, Georgia, serif',
  sans: 'Manrope, Helvetica, Arial, sans-serif',
  /** v2: Inter (display optical size) for kinetic captions, the Apple-keynote voice next to Anton's poster voice */
  kin: 'Inter, Manrope, Helvetica, Arial, sans-serif',
};

/** The 3:4 stage inside the 9:16 frame: every graphic, source and caption lives in y 240..1680. */
export const STAGE = { top: 240, bottom: 1680 };
const paperBg = `url(${staticFile('img/paper.jpg')})`;

/** A paper cut-out card: textured paper, hard offset shadow, tiny boil. */
export const Paper: React.FC<{
  x: number; y: number; w: number; h: number; rot?: number; s?: number; step: number; seed: number;
  color?: string; radius?: number; children?: React.ReactNode; style?: React.CSSProperties; border?: string; opacity?: number;
}> = ({ x, y, w, h, rot = 0, s = 1, step, seed, color = C.paper, radius = 10, children, style, border, opacity = 1 }) =>
  s <= 0.001 ? null : (
    <div
      style={{
        position: 'absolute', left: x, top: y, width: w, height: h, opacity,
        transform: `${boilT(step, seed, 1.1)} rotate(${rot}deg) scale(${s})`, transformOrigin: 'center',
        backgroundColor: color, backgroundImage: paperBg, backgroundBlendMode: 'multiply', backgroundSize: '512px',
        borderRadius: radius, boxShadow: `10px 12px 0 ${C.shadow}`, border, overflow: 'hidden', ...style,
      }}
    >
      {children}
    </div>
  );

/** Headline: Anton caps; each word zooms in on its own beat (blur → sharp, 1.12 → 1). words: [text, startTime, accent?] */
export const Headline: React.FC<P & { words: [string, number, string?][]; y?: number; size?: number }> = ({
  t, step, words, y = 262, size = 104,
}) => (
  <div style={{ position: 'absolute', top: y, width: '100%', textAlign: 'center', fontFamily: FONT.head,
    fontSize: size, lineHeight: 1.02, letterSpacing: 1 }}>
    {words.map(([w, t0, col], i) => {
      if (t < t0) return null;
      const z = easeOut(prog(t, t0, 0.26));
      return (
        <span key={i} style={{ display: 'inline-block', margin: '0 14px', color: col ?? C.paper, opacity: 0.25 + 0.75 * z,
          transform: `${boilT(step, 20 + i, 0.9)} scale(${1.12 - 0.12 * z})`, filter: z < 1 ? `blur(${(1 - z) * 7}px)` : undefined,
          textShadow: `7px 8px 0 ${C.shadow}`, WebkitTextStroke: `14px ${C.navy}`, paintOrder: 'stroke fill' }}>
          {w}
        </span>
      );
    })}
  </div>
);

/** Six paper dominoes with pips; one tips over as each step of the chain is proven. */
export const Domino: React.FC<{ n: number; w: number; fall: number; active?: boolean; step: number; seed: number }> = ({
  n, w, fall, active, step, seed,
}) => {
  const h = w * 1.85;
  const pip = w * 0.15;
  const layouts: Record<number, [number, number][]> = {
    1: [[0.5, 0.5]], 2: [[0.3, 0.3], [0.7, 0.7]], 3: [[0.27, 0.27], [0.5, 0.5], [0.73, 0.73]],
    4: [[0.3, 0.3], [0.7, 0.3], [0.3, 0.7], [0.7, 0.7]], 5: [[0.28, 0.28], [0.72, 0.28], [0.5, 0.5], [0.28, 0.72], [0.72, 0.72]],
    6: [[0.3, 0.25], [0.7, 0.25], [0.3, 0.5], [0.7, 0.5], [0.3, 0.75], [0.7, 0.75]],
  };
  return (
    <div style={{ position: 'relative', width: w, height: h, transformOrigin: '100% 100%',
      transform: `${boilT(step, seed, 0.7)} rotate(${fall * 72}deg)` }}>
      <div style={{ position: 'absolute', inset: 0, borderRadius: w * 0.16, backgroundColor: active ? C.yellow : C.paper,
        backgroundImage: paperBg, backgroundBlendMode: 'multiply', backgroundSize: '256px',
        border: `${Math.max(2, w * 0.05)}px solid ${C.ink}`, boxShadow: `${w * 0.1}px ${w * 0.12}px 0 ${C.shadow}` }} />
      <div style={{ position: 'absolute', left: w * 0.14, right: w * 0.14, top: h * 0.5 - 1.5, height: 3, background: C.ink, opacity: 0.85 }} />
      {[0, 1].map((half) =>
        (layouts[half === 0 ? n : 1] ?? []).map(([px, py], i) =>
          half === 1 ? null : (
            <div key={`${half}-${i}`} style={{ position: 'absolute', width: pip, height: pip, borderRadius: '50%', background: C.ink,
              left: px * w - pip / 2, top: py * h * 0.5 - pip / 2 + h * 0.5 * half }} />
          ),
        ),
      )}
      {/* lower half carries the step number in the series serif */}
      <div style={{ position: 'absolute', top: h * 0.52, width: '100%', textAlign: 'center', fontFamily: FONT.serif,
        fontSize: w * 0.5, color: C.ink, lineHeight: `${h * 0.45}px` }}>{n}</div>
    </div>
  );
};

/** Six-domino tracker (generic): tips[i] = when domino i falls; enterAt = when the row slides in. */
export const TrackerRow: React.FC<P & { visible: boolean; tips: number[]; enterAt: number }> = ({ t, step, visible, tips, enterAt }) => {
  if (!visible) return null;
  const w = 48;
  const enter = easeOut(prog(t, enterAt - 0.05, 0.35));
  // current step = first domino not yet fallen
  const cur = tips.findIndex((tt) => t < tt);
  return (
    <div style={{ position: 'absolute', top: 398 - (1 - enter) * 40, left: 0, width: '100%', display: 'flex', justifyContent: 'center',
      gap: 26, opacity: enter }}>
      {[1, 2, 3, 4, 5, 6].map((n, i) => {
        const fall = clamp(kf(t, [[tips[i], 0], [tips[i] + 0.28, 1]], easeIn));
        return <Domino key={n} n={n} w={w} fall={fall} active={i === cur} step={step} seed={40 + i} />;
      })}
    </div>
  );
};
export const Tracker: React.FC<P & { visible: boolean }> = (p) => <TrackerRow {...p} tips={TIPS} enterAt={S.dc} />;

/** Captions: the VO's own words (ElevenLabs alignment), ≤4 per chunk, broken on punctuation.
 *  Apple-keynote reveal: each word blurs/zooms in as it is spoken; key words stay yellow. Never over the host's mouth. */
export type CapWord = { w: string; s: number; e: number };
export type Chunk = { words: CapWord[]; s: number; e: number };
export const buildChunks = (words: CapWord[]): Chunk[] => {
  const out: Chunk[] = [];
  let cur: CapWord[] = [];
  words.forEach((w, i) => {
    cur.push(w);
    const brk = /[.,?!:…]$/.test(w.w) || cur.length >= 4;
    if (brk || i === words.length - 1) {
      out.push({ words: cur, s: cur[0].s, e: cur[cur.length - 1].e });
      cur = [];
    }
  });
  return out;
};
const bare = (w: string) => w.toLowerCase().replace(/[.,?!:…]/g, '');
/** generic caption track: chunks, key-word regex, caption column per time ([left, right] insets) */
export const CaptionTrack: React.FC<P & { chunks: Chunk[]; keyRe: RegExp; box: (t: number) => [number, number]; y?: number; keyColor?: (w: string) => string | undefined }> = ({
  t, step, chunks, keyRe, box, y = 1500, keyColor,
}) => {
  const idx = chunks.findIndex((c, i) => t >= c.s - 0.06 && (i === chunks.length - 1 ? t < c.e + 0.8 : t < chunks[i + 1].s - 0.06));
  if (idx < 0) return null;
  const c = chunks[idx];
  const [l, r] = box(t);
  return (
    <div style={{ position: 'absolute', top: y, left: l, right: r, textAlign: 'center', fontFamily: FONT.kin, fontWeight: 800,
      fontSize: 54, lineHeight: 1.18, letterSpacing: -0.6, color: C.paper, transform: boilT(step, 9, 0.4),
      textShadow: `0 2px 0 ${C.navy}, 3px 5px 0 ${C.shadow}`, fontVariationSettings: '"opsz" 32' }}>
      {c.words.map((w, i) => {
        const z = easeOut(prog(t, w.s - 0.04, 0.2));
        const k = keyRe.test(bare(w.w));
        return (
          <span key={i} style={{ display: 'inline-block', marginLeft: i === 0 ? 0 : 14, opacity: z,
            color: k ? (keyColor?.(bare(w.w)) ?? C.yellow) : C.paper,
            transform: `scale(${1.14 - 0.14 * z})`, filter: z > 0 && z < 1 ? `blur(${(1 - z) * 8}px)` : undefined }}>
            {w.w}
          </span>
        );
      })}
    </div>
  );
};
const CHUNKS = buildChunks(WORDS);
const KEY = /^(chatgpt|ai|three|india|50%|16%|32|knock-on|mostly|true)$/;
/** caption column per host position: [left, right] insets */
const capBox = (t: number): [number, number] => {
  if (t < S.fake) return [50, 470]; // host bottom-right
  if (t >= S.verdict && t < S.outro) return [50, 470]; // host bottom-right
  if (t >= S.outro) return [400, 40]; // host bottom-left
  return [70, 70];
};
export const Captions: React.FC<P & { y?: number }> = (p) => <CaptionTrack {...p} chunks={CHUNKS} keyRe={KEY} box={capBox} />;

/** Highlighter pen: a marker stroke sized to its text that always completes its swipe (p 0→1). */
export const Highlighter: React.FC<{ p: number; color?: string; children: React.ReactNode; tilt?: number }> = ({ p, color = C.yellow, children, tilt = -1.2 }) => {
  const q = easeOut(clamp(p));
  return (
    <span style={{ position: 'relative', display: 'inline-block' }}>
      {q > 0 && (
        <svg viewBox="0 0 100 40" preserveAspectRatio="none" style={{ position: 'absolute', left: '-4%', width: '108%', top: '26%', height: '66%',
          overflow: 'visible', transform: `rotate(${tilt}deg)`, clipPath: `inset(-20% ${(1 - q) * 100}% -20% -5%)`, mixBlendMode: 'multiply' }}>
          <path d="M 1.5 9 C 20 6.5 60 5 98.5 7.5 L 99 31 C 70 35 30 36.5 0.5 33.5 Z" fill={color} />
          <path d="M 1 9 C 0 18 0 26 0.5 33.5" stroke={color} strokeWidth={3} fill="none" strokeLinecap="round" />
          <path d="M 98.5 7.5 C 100 16 100 24 99 31" stroke={color} strokeWidth={3} fill="none" strokeLinecap="round" />
        </svg>
      )}
      <span style={{ position: 'relative' }}>{children}</span>
    </span>
  );
};

/** Source tag: small paper label, Vox/Veritasium style. */
export const Source: React.FC<P & { text: string; t0: number; t1: number; x?: number; y?: number }> = ({ t, step, text, t0, t1, x = 54, y = 1420 }) => {
  if (t < t0 || t > t1) return null;
  const p = pop(t, t0, 0.3);
  return (
    <div style={{ position: 'absolute', left: x, top: y, transform: `${boilT(step, 77, 0.6)} rotate(-1.2deg) scale(${p})`,
      transformOrigin: 'left center', backgroundColor: C.paper, backgroundImage: paperBg, backgroundBlendMode: 'multiply',
      padding: '8px 14px 7px', fontFamily: FONT.sans, fontWeight: 700, fontSize: 21, letterSpacing: 1.2, color: C.ink,
      boxShadow: `5px 6px 0 ${C.shadow}`, maxWidth: 900 }}>
      <span style={{ fontWeight: 800, opacity: 0.55 }}>SOURCE · </span>{text}
    </div>
  );
};

/** Vertical photo credit along a card edge. */
export const Credit: React.FC<{ text: string; x: number; y: number; rot?: number }> = ({ text, x, y, rot = -90 }) => (
  <div style={{ position: 'absolute', left: x, top: y, transform: `rotate(${rot}deg)`, transformOrigin: 'left top', whiteSpace: 'nowrap',
    fontFamily: FONT.sans, fontWeight: 700, fontSize: 17, letterSpacing: 1.6, color: 'rgba(242,237,228,0.85)' }}>
    {text}
  </div>
);

/** Hand-drawn stroke that draws on (Trim Paths). */
export const Draw: React.FC<{ d: string; p: number; color?: string; width?: number; dash?: string }> = ({ d, p, color = C.red, width = 9, dash }) => (
  <path d={d} pathLength={1} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round"
    strokeDasharray={dash ?? '1 1'} strokeDashoffset={dash ? 0 : 1 - clamp(p)} opacity={p > 0 ? 1 : 0} />
);

/** Big number that counts up on the beat (Prata serif). */
export const Counter: React.FC<{ t: number; t0: number; dur: number; to: number; prefix?: string; suffix?: string; size: number; color?: string }> = ({
  t, t0, dur, to, prefix = '+', suffix = '%', size, color = C.ink,
}) => {
  const v = Math.round(to * easeOut(prog(snap(t), t0, dur)));
  return <span style={{ fontFamily: FONT.serif, fontSize: size, color, lineHeight: 1 }}>{prefix}{v}{suffix}</span>;
};

/** Texture pass: grain (changes per drawing), dust, vignette, gate weave applied by caller. */
export const Texture: React.FC<{ step: number }> = ({ step }) => {
  const g = Math.floor(rand6(step)) % 6;
  const d = step % 3;
  return (
    <>
      <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(4,8,30,0.38) 100%)' }} />
      <img src={staticFile(`img/grain_${g}.png`)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', mixBlendMode: 'overlay', opacity: 0.55 }} />
      <img src={staticFile(`img/dust_${d}.png`)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', opacity: 0.5 }} />
    </>
  );
};
const rand6 = (n: number) => (Math.abs(Math.sin(n * 91.7) * 1000) % 6);
