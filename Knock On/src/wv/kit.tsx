/**
 * STAY TUNED (WandaVision essay) kit: Apple HIG type on a 4:3 frame.
 * Design tokens live in projects/wandavision-essay/BIBLE.md. Everything here is data-driven from tl JSON.
 */
import React from 'react';
import { AbsoluteFill, Easing, OffthreadVideo, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

export const W = 1440, H = 1080, M = 96;
export const C = { ink: '#0B0B0C', paper: '#F5F5F7', grey: '#86868B', hair: 'rgba(255,255,255,.18)', red: '#FF453A' };
export const SF = '"SF", -apple-system, sans-serif', NY = '"NY", Georgia, serif', MONO = '"SFMono", Menlo, monospace';
const ease = Easing.bezier(0.25, 0.1, 0.25, 1);

export const loadFonts = async () => {
  const faces = [
    new FontFace('SF', `url(${staticFile('fonts/apple/SFNS.ttf')})`, { weight: '100 1000' }),
    new FontFace('SF', `url(${staticFile('fonts/apple/SFNSItalic.ttf')})`, { weight: '100 1000', style: 'italic' }),
    new FontFace('SFMono', `url(${staticFile('fonts/apple/SFNSMono.ttf')})`, { weight: '100 1000' }),
    new FontFace('NY', `url(${staticFile('fonts/apple/NewYork.ttf')})`, { weight: '100 1000' }),
    new FontFace('NY', `url(${staticFile('fonts/apple/NewYorkItalic.ttf')})`, { weight: '100 1000', style: 'italic' }),
  ];
  await Promise.all(faces.map((f) => f.load().then((l) => document.fonts.add(l))));
};

/** In/out envelope for an overlay of `d` seconds: 0→1→0 with 12-frame ease, plus a 10 px rise. */
export const useInOut = (d: number, inF = 12, outF = 10) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig();
  const end = Math.max(4, Math.round(d * fps));
  const i1 = Math.max(1, Math.min(inF, Math.floor(end / 2)));
  const o1 = Math.max(1, Math.min(outF, end - i1 - 1));
  const a = interpolate(f, [0, i1, end - o1, end], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
  return { a, y: (1 - interpolate(f, [0, i1], [0, 1], { extrapolateRight: 'clamp', easing: ease })) * 10, f, fps };
};

// ---------- footage ----------
export type ShotT = {
  t: number; d: number; src: string; in: number; size: [number, number]; crop: [number, number, number, number];
  slot?: 'full' | 'left' | 'right' | 'inset' | 'crt'; push?: number; focus?: [number, number]; fx?: 'bw' | 'dim' | 'lift' | 'none';
  rate?: number; label?: string; meta?: string;
};

/** Box the slot occupies on the 4:3 canvas. Diptych panels are 4:3 too. */
export const slotBox = (slot: ShotT['slot']) => {
  const pw = (W - 2 * 56 - 24) / 2, ph = pw * 0.75, top = (H - ph) / 2 - 20;
  if (slot === 'left') return { x: 56, y: top, w: pw, h: ph };
  if (slot === 'right') return { x: 56 + pw + 24, y: top, w: pw, h: ph };
  if (slot === 'inset') return { x: W - M - 520, y: M, w: 520, h: 390 };
  if (slot === 'crt') return { x: (W - 760) / 2, y: 190, w: 760, h: 570 };
  return { x: 0, y: 0, w: W, h: H };
};

/** Native active picture fitted INSIDE the slot (letterbox/pillarbox, never stretch), with a slow push toward `focus`. */
export const Shot: React.FC<{ s: ShotT }> = ({ s }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig();
  const box = slotBox(s.slot);
  const [cx, cy, cw, ch] = s.crop;
  const ar = cw / ch;
  // fit active picture in box
  let dw = box.w, dh = box.w / ar;
  if (dh > box.h) { dh = box.h; dw = box.h * ar; }
  const ox = box.x + (box.w - dw) / 2, oy = box.y + (box.h - dh) / 2;
  const k = dw / cw; // source px -> canvas px
  const push = 1 + (s.push ?? 0.035) * (f / Math.max(1, s.d * fps));
  const [fx0, fy0] = s.focus ?? [0.5, 0.5];
  const filt = s.fx === 'bw' ? 'grayscale(1) contrast(1.05)' : s.fx === 'dim' ? 'brightness(.45) saturate(.6)' : s.fx === 'lift' ? 'brightness(1.45) contrast(1.06)' : 'none';
  const crt = s.slot === 'crt';
  return (
    <>
    {crt && <div style={{ position: 'absolute', left: box.x - 46, top: box.y - 46, width: box.w + 92, height: box.h + 150, borderRadius: 64,
      background: 'linear-gradient(180deg,#2a2a2c,#121213)', boxShadow: '0 40px 120px rgba(0,0,0,.7), inset 0 1px 0 rgba(255,255,255,.12)' }}>
      <div style={{ position: 'absolute', right: 70, bottom: 30, width: 34, height: 34, borderRadius: 17, background: '#3a3a3c' }} />
      <div style={{ position: 'absolute', right: 120, bottom: 30, width: 34, height: 34, borderRadius: 17, background: '#3a3a3c' }} />
    </div>}
    <div style={{ position: 'absolute', left: ox, top: oy, width: dw, height: dh, overflow: 'hidden', background: '#000',
      borderRadius: crt ? 46 : s.slot && s.slot !== 'full' ? 14 : 0 }}>
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${push})`, transformOrigin: `${fx0 * 100}% ${fy0 * 100}%` }}>
        <OffthreadVideo muted src={staticFile(s.src)} trimBefore={Math.round(s.in * fps)} playbackRate={s.rate ?? 1}
          style={{ position: 'absolute', left: -cx * k, top: -cy * k, width: s.size[0] * k, height: s.size[1] * k, filter: filt }} />
      </div>
      {crt && <div style={{ position: 'absolute', inset: 0, borderRadius: 46, boxShadow: 'inset 0 0 90px rgba(0,0,0,.85)',
        background: 'radial-gradient(ellipse at 30% 20%, rgba(255,255,255,.10), rgba(255,255,255,0) 45%), repeating-linear-gradient(0deg, rgba(0,0,0,.16) 0 2px, rgba(0,0,0,0) 2px 4px)' }} />}
    </div>
    </>
  );
};

/** SF Mono source tag, lower-left of the shot's slot. Present on every evidence clip. */
export const SourceTag: React.FC<{ s: ShotT }> = ({ s }) => {
  const { a } = useInOut(s.d, 10, 6);
  if (!s.label) return null;
  const box = slotBox(s.slot);
  const diptych = s.slot === 'left' || s.slot === 'right';
  const y = diptych ? box.y + box.h + 18 : H - 64;
  const x = diptych ? box.x + 4 : M;
  return (
    <div style={{ position: 'absolute', left: x, top: y, opacity: a * (diptych ? 1 : 0.78), fontFamily: MONO, fontSize: diptych ? 17 : 15,
      letterSpacing: '0.08em', textTransform: 'uppercase', color: C.paper, whiteSpace: 'nowrap',
      textShadow: diptych ? 'none' : '0 1px 8px rgba(0,0,0,.6)' }}>
      {diptych ? <div style={{ fontFamily: SF, fontSize: 24, fontWeight: 600, letterSpacing: '-0.01em', textTransform: 'none', marginBottom: 6 }}>{s.label}</div> : null}
      <span style={{ color: diptych ? C.grey : C.paper }}>{diptych ? s.meta : `${s.label}${s.meta ? '  ·  ' + s.meta : ''}`}</span>
    </div>
  );
};

// ---------- overlays ----------
export type Ov = { t: number; d: number; kind: string; [k: string]: any };

const Scrim: React.FC<{ a: number; from?: number; strength?: number }> = ({ a, from = 0.55, strength = 0.75 }) => (
  <AbsoluteFill style={{ opacity: a, background: `linear-gradient(180deg, rgba(0,0,0,0) ${from * 100}%, rgba(0,0,0,${strength}) 100%)` }} />
);

/** Main title: Apple keynote register. */
const Title: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, y, f, fps } = useInOut(o.d, 18, 14);
  const a2 = interpolate(f, [0.5 * fps, 0.5 * fps + 14], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ background: o.bg === false ? 'transparent' : C.ink, opacity: o.bg === false ? 1 : a }}>
      <div style={{ position: 'absolute', left: M, right: M, top: 380, opacity: a, transform: `translateY(${y}px)` }}>
        <div style={{ fontFamily: MONO, fontSize: 18, letterSpacing: '0.14em', color: C.grey, textTransform: 'uppercase', marginBottom: 26 }}>{o.over}</div>
        <div style={{ fontFamily: SF, fontWeight: 700, fontSize: 148, letterSpacing: '-0.045em', lineHeight: 0.95, color: C.paper }}>{o.title}</div>
        <div style={{ opacity: a2, fontFamily: SF, fontWeight: 400, fontSize: 36, letterSpacing: '-0.01em', color: '#D2D2D7', marginTop: 30, maxWidth: 980 }}>{o.sub}</div>
      </div>
      <div style={{ position: 'absolute', left: M, bottom: 80, opacity: a2 * a, fontFamily: MONO, fontSize: 16, letterSpacing: '0.12em', color: C.grey, textTransform: 'uppercase' }}>{o.foot}</div>
    </AbsoluteFill>
  );
};

/** Era chapter card: giant decade in SF Pro Display over a dimmed frame of the era. */
const Era: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, y, f, fps } = useInOut(o.d, 10, 10);
  const n = interpolate(f, [0, 0.6 * fps], [o.from ?? o.year, o.year], { extrapolateRight: 'clamp', easing: ease });
  const col = o.accent ?? C.paper;
  return (
    <AbsoluteFill style={{ opacity: a }}>
      <AbsoluteFill style={{ background: 'rgba(11,11,12,.62)' }} />
      <div style={{ position: 'absolute', left: M, bottom: 150, transform: `translateY(${y}px)` }}>
        <div style={{ fontFamily: MONO, fontSize: 18, letterSpacing: '0.14em', color: C.grey, textTransform: 'uppercase', marginBottom: 8 }}>{o.over}</div>
        <div style={{ fontFamily: SF, fontWeight: 700, fontSize: 260, letterSpacing: '-0.055em', lineHeight: 0.9, color: col, fontVariantNumeric: 'tabular-nums' }}>
          {Math.round(n / 10) * 10}s
        </div>
        <div style={{ fontFamily: SF, fontWeight: 500, fontSize: 34, letterSpacing: '-0.01em', color: C.paper, marginTop: 18 }}>{o.line}</div>
        <div style={{ fontFamily: MONO, fontSize: 16, letterSpacing: '0.1em', color: C.grey, textTransform: 'uppercase', marginTop: 14 }}>{o.meta}</div>
      </div>
    </AbsoluteFill>
  );
};

/** Scholar quote in New York. Optional dim over footage. */
const Quote: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, y } = useInOut(o.d, 14, 12);
  return (
    <AbsoluteFill style={{ opacity: a }}>
      <AbsoluteFill style={{ background: o.solid ? C.ink : 'rgba(11,11,12,.78)' }} />
      <div style={{ position: 'absolute', left: M + 40, right: M + 80, top: o.top ?? 330, transform: `translateY(${y}px)` }}>
        <div style={{ width: 44, height: 2, background: o.accent ?? C.paper, marginBottom: 34 }} />
        <div style={{ fontFamily: NY, fontStyle: 'italic', fontSize: o.size ?? 58, lineHeight: 1.18, letterSpacing: '-0.01em', color: C.paper }}>{o.quote}</div>
        <div style={{ fontFamily: SF, fontWeight: 600, fontSize: 26, color: C.paper, marginTop: 40 }}>{o.who}</div>
        <div style={{ fontFamily: MONO, fontSize: 16, letterSpacing: '0.08em', color: C.grey, textTransform: 'uppercase', marginTop: 8 }}>{o.work}</div>
      </div>
    </AbsoluteFill>
  );
};

/** Keynote kicker: one phrase, centred, on black or over footage. */
const Kicker: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, y } = useInOut(o.d, 8, 8);
  return (
    <AbsoluteFill style={{ opacity: a, alignItems: 'center', justifyContent: 'center', background: o.solid ? C.ink : 'transparent' }}>
      {!o.solid && <AbsoluteFill style={{ background: 'rgba(0,0,0,.45)' }} />}
      <div style={{ transform: `translateY(${y}px)`, textAlign: 'center', padding: '0 120px' }}>
        <div style={{ fontFamily: SF, fontWeight: 700, fontSize: o.size ?? 104, letterSpacing: '-0.04em', lineHeight: 1, color: o.accent ?? C.paper }}>{o.text}</div>
        {o.sub && <div style={{ fontFamily: MONO, fontSize: 18, letterSpacing: '0.14em', textTransform: 'uppercase', color: C.grey, marginTop: 28 }}>{o.sub}</div>}
      </div>
    </AbsoluteFill>
  );
};

/** Stat row: numerals count up (Apple keynote). items: [{n, pre, suf, label}] */
const Stat: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, f, fps } = useInOut(o.d, 10, 10);
  return (
    <AbsoluteFill style={{ opacity: a, background: o.solid === false ? 'rgba(11,11,12,.7)' : C.ink }}>
      <div style={{ position: 'absolute', left: M, top: 170, fontFamily: MONO, fontSize: 18, letterSpacing: '0.14em', color: C.grey, textTransform: 'uppercase' }}>{o.over}</div>
      <div style={{ position: 'absolute', left: M, right: M, top: 330, display: 'flex', gap: 80 }}>
        {o.items.map((it: any, i: number) => {
          const st = (it.at ?? i * 1.2) * fps;
          const p = interpolate(f, [st, st + 0.9 * fps], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
          return (
            <div key={i} style={{ opacity: interpolate(f, [st, st + 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) }}>
              <div style={{ fontFamily: SF, fontWeight: 700, fontSize: 230, letterSpacing: '-0.06em', lineHeight: 0.9, color: it.accent ?? C.paper, fontVariantNumeric: 'tabular-nums' }}>
                {it.pre ?? ''}{Math.round(it.n * p)}{it.suf ?? ''}
              </div>
              <div style={{ fontFamily: SF, fontWeight: 500, fontSize: 30, color: '#D2D2D7', marginTop: 20 }}>{it.label}</div>
            </div>
          );
        })}
      </div>
      <div style={{ position: 'absolute', left: M, bottom: 80, fontFamily: MONO, fontSize: 15, letterSpacing: '0.08em', color: C.grey, textTransform: 'uppercase' }}>{o.source}</div>
    </AbsoluteFill>
  );
};

/** Callout: hairline from a label to a point of interest, ring at the point. x,y in canvas px. */
const Callout: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, f, fps } = useInOut(o.d, 9, 8);
  const draw = interpolate(f, [0, 0.35 * fps], [0, 1], { extrapolateRight: 'clamp', easing: ease });
  const lx = o.lx ?? (o.x > W / 2 ? o.x - 300 : o.x + 300), ly = o.ly ?? o.y - 140;
  const col = o.accent ?? C.paper;
  return (
    <AbsoluteFill style={{ opacity: a }}>
      <svg width={W} height={H} style={{ position: 'absolute' }}>
        <line x1={o.x} y1={o.y} x2={o.x + (lx - o.x) * draw} y2={o.y + (ly - o.y) * draw} stroke={col} strokeWidth={2} />
        <circle cx={o.x} cy={o.y} r={o.r ?? 26} fill="none" stroke={col} strokeWidth={2} opacity={draw} />
      </svg>
      <div style={{ position: 'absolute', left: lx > o.x ? lx + 12 : undefined, right: lx > o.x ? undefined : W - lx + 12, top: ly - 22,
        opacity: draw, textAlign: lx > o.x ? 'left' : 'right' }}>
        <div style={{ display: 'inline-block', padding: '10px 16px', borderRadius: 12, background: 'rgba(20,20,22,.72)', backdropFilter: 'blur(18px)',
          border: `1px solid ${C.hair}` }}>
          <div style={{ fontFamily: SF, fontWeight: 600, fontSize: 26, letterSpacing: '-0.01em', color: col }}>{o.text}</div>
          {o.sub && <div style={{ fontFamily: MONO, fontSize: 14, letterSpacing: '0.08em', color: C.grey, textTransform: 'uppercase', marginTop: 4 }}>{o.sub}</div>}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Lower note: a short analytic line bottom-left over footage (frosted pill). Used for formal-analysis labels. */
const Note: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, y } = useInOut(o.d, 9, 8);
  return (
    <AbsoluteFill style={{ opacity: a }}>
      <Scrim a={1} from={0.62} strength={0.55} />
      <div style={{ position: 'absolute', left: M, bottom: o.bottom ?? 118, transform: `translateY(${y}px)`, maxWidth: 1060 }}>
        {o.over && <div style={{ fontFamily: MONO, fontSize: 15, letterSpacing: '0.12em', color: o.accent ?? C.grey, textTransform: 'uppercase', marginBottom: 10 }}>{o.over}</div>}
        <div style={{ fontFamily: SF, fontWeight: 600, fontSize: o.size ?? 40, letterSpacing: '-0.02em', lineHeight: 1.12, color: C.paper }}>{o.text}</div>
      </div>
    </AbsoluteFill>
  );
};

/** Section heading strip over a diptych. */
const Head: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, y } = useInOut(o.d, 9, 8);
  return (
    <div style={{ position: 'absolute', left: 56 + 4, top: 104, opacity: a, transform: `translateY(${y}px)` }}>
      <div style={{ fontFamily: MONO, fontSize: 16, letterSpacing: '0.14em', color: o.accent ?? C.grey, textTransform: 'uppercase' }}>{o.over}</div>
      <div style={{ fontFamily: SF, fontWeight: 700, fontSize: 52, letterSpacing: '-0.035em', color: C.paper, marginTop: 6 }}>{o.text}</div>
    </div>
  );
};

/** Period bumpers, redrawn minimal: static, stand-by card, rewind tracking. */
const Bumper: React.FC<{ o: Ov }> = ({ o }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig();
  const end = Math.round(o.d * fps);
  if (o.style === 'static') {
    const cells = 72, rows = 54, seed = f;
    return (
      <AbsoluteFill style={{ background: '#111' }}>
        <svg width={W} height={H} viewBox={`0 0 ${cells} ${rows}`} preserveAspectRatio="none" style={{ position: 'absolute', imageRendering: 'pixelated' }}>
          {Array.from({ length: rows }).map((_, r) => Array.from({ length: cells }).map((__, c) => {
            const v = Math.floor(random(`s${seed}-${r}-${c}`) * 255);
            return <rect key={`${r}-${c}`} x={c} y={r} width={1} height={1} fill={`rgb(${v},${v},${v})`} />;
          }))}
        </svg>
      </AbsoluteFill>
    );
  }
  if (o.style === 'standby') {
    const r = Math.max(1, Math.min(6, Math.floor(end / 2) - 1));
    const a = interpolate(f, [0, r, Math.max(r + 1, end - r), Math.max(r + 2, end)], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
    return (
      <AbsoluteFill style={{ background: C.ink, alignItems: 'center', justifyContent: 'center', opacity: a }}>
        <div style={{ fontFamily: MONO, fontSize: 18, letterSpacing: '0.2em', color: C.grey, textTransform: 'uppercase' }}>{o.over ?? 'Please stand by'}</div>
        <div style={{ fontFamily: SF, fontWeight: 700, fontSize: 92, letterSpacing: '-0.04em', color: C.paper, marginTop: 18 }}>{o.text}</div>
      </AbsoluteFill>
    );
  }
  // rewind: tracking bars + glyph, drawn over footage
  const ys = [0.18, 0.55, 0.81].map((p, i) => ((p + f * (0.023 + i * 0.011)) % 1) * H);
  return (
    <AbsoluteFill>
      {ys.map((yy, i) => <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: yy, height: 10 + i * 6, background: 'rgba(255,255,255,.22)', filter: 'blur(3px)' }} />)}
      <div style={{ position: 'absolute', right: M, top: 80, fontFamily: SF, fontWeight: 700, fontSize: 56, color: C.paper, letterSpacing: '-0.06em' }}>◀◀</div>
      <div style={{ position: 'absolute', right: M, top: 150, fontFamily: MONO, fontSize: 16, letterSpacing: '0.14em', color: C.paper, textTransform: 'uppercase' }}>{o.text ?? 'Rewind'}</div>
    </AbsoluteFill>
  );
};

/** Works cited / end card. */
const Cite: React.FC<{ o: Ov }> = ({ o }) => {
  const { a } = useInOut(o.d, 14, 18);
  return (
    <AbsoluteFill style={{ background: C.ink, opacity: a }}>
      <div style={{ position: 'absolute', left: M, top: 110, fontFamily: MONO, fontSize: 17, letterSpacing: '0.14em', color: C.grey, textTransform: 'uppercase' }}>{o.over ?? 'Works cited'}</div>
      <div style={{ position: 'absolute', left: M, right: M, top: 170 }}>
        {o.lines.map((l: string, i: number) => (
          <div key={i} style={{ fontFamily: SF, fontSize: o.size ?? 22, lineHeight: 1.45, color: i % 1 === 0 ? '#D2D2D7' : C.paper, marginBottom: 10 }}
            dangerouslySetInnerHTML={{ __html: l }} />
        ))}
      </div>
      {o.foot && <div style={{ position: 'absolute', left: M, right: M, bottom: 80, fontFamily: MONO, fontSize: 14, letterSpacing: '0.06em', color: C.grey, lineHeight: 1.6 }}>{o.foot}</div>}
    </AbsoluteFill>
  );
};

/** TV-guide schedule: the essay's roadmap. rows: [{ep, era, refs, accent?}] cards arrive every `step` s. */
const Guide: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, f, fps } = useInOut(o.d, 10, 10);
  const cw = (W - 2 * M - 2 * 20) / 3, ch = 196;
  return (
    <AbsoluteFill style={{ background: C.ink, opacity: a }}>
      <div style={{ position: 'absolute', left: M, top: 92, fontFamily: MONO, fontSize: 17, letterSpacing: '0.14em', color: C.grey, textTransform: 'uppercase' }}>{o.over}</div>
      <div style={{ position: 'absolute', left: M, top: 120, fontFamily: SF, fontWeight: 700, fontSize: 58, letterSpacing: '-0.035em', color: C.paper }}>{o.title}</div>
      {o.rows.map((r: any, i: number) => {
        const st = (o.lead ?? 0.4) * fps + i * (o.step ?? 0.9) * fps;
        const p = interpolate(f, [st, st + 9], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
        const x = M + (i % 3) * (cw + 20), y = 236 + Math.floor(i / 3) * (ch + 20);
        return (
          <div key={i} style={{ position: 'absolute', left: x, top: y + (1 - p) * 12, width: cw, height: ch, opacity: p, borderRadius: 22,
            background: 'rgba(255,255,255,.055)', border: `1px solid ${C.hair}`, padding: '22px 26px', boxSizing: 'border-box' }}>
            <div style={{ fontFamily: MONO, fontSize: 15, letterSpacing: '0.12em', color: r.accent ?? C.grey, textTransform: 'uppercase' }}>Episode {r.ep}</div>
            <div style={{ fontFamily: SF, fontWeight: 700, fontSize: 54, letterSpacing: '-0.04em', color: r.accent ?? C.paper, marginTop: 8 }}>{r.era}</div>
            <div style={{ fontFamily: SF, fontSize: 21, color: '#A1A1A6', marginTop: 10, lineHeight: 1.3 }}>{r.refs}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** Reset counter, top-right: the essay's running tally of sitcom resets. */
const Counter: React.FC<{ o: Ov }> = ({ o }) => {
  const { a, f, fps } = useInOut(o.d, 6, 10);
  const pop = interpolate(f, [0, 4, 10], [1.25, 0.96, 1], { extrapolateRight: 'clamp' });
  const col = o.fail ? C.red : C.paper;
  return (
    <div style={{ position: 'absolute', right: M, top: 76, opacity: a, display: 'flex', alignItems: 'center', gap: 14, padding: '12px 20px',
      borderRadius: 999, background: 'rgba(20,20,22,.66)', backdropFilter: 'blur(18px)', border: `1px solid ${C.hair}` }}>
      <svg width={26} height={26} viewBox="0 0 26 26"><path d="M13 3a10 10 0 1 1-9.4 6.6" fill="none" stroke={col} strokeWidth={2.4} strokeLinecap="round" />
        <path d="M2.5 3.5v6.5H9" fill="none" stroke={col} strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round" /></svg>
      <div style={{ fontFamily: MONO, fontSize: 19, letterSpacing: '0.14em', color: col, textTransform: 'uppercase' }}>
        {o.label ?? 'Reset'} <span style={{ display: 'inline-block', transform: `scale(${pop})`, fontWeight: 700 }}>{o.text ?? String(o.n).padStart(2, '0')}</span>
      </div>
    </div>
  );
};

/** CRT switch-off: picture collapses to a line, then a dot, then black. Drawn over black. */
const TvOff: React.FC<{ o: Ov }> = ({ o }) => {
  const f = useCurrentFrame(), { fps } = useVideoConfig();
  const t = f / fps, d = o.d;
  const h = interpolate(t, [0, d * 0.35], [H, 4], { extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) });
  const w = interpolate(t, [d * 0.35, d * 0.7], [W, 6], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) });
  const a = interpolate(t, [d * 0.7, d], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ background: '#000', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ width: w, height: h, background: '#F5F5F7', opacity: a, borderRadius: 4, boxShadow: '0 0 40px 8px rgba(245,245,247,.55)' }} />
    </AbsoluteFill>
  );
};

/** Accent wash (red = the real intrudes). */
const Flash: React.FC<{ o: Ov }> = ({ o }) => {
  const { a } = useInOut(o.d, 2, 6);
  return <AbsoluteFill style={{ background: o.color ?? C.red, opacity: a * (o.strength ?? 0.35), mixBlendMode: 'screen' }} />;
};

export const Overlay: React.FC<{ o: Ov }> = ({ o }) => {
  switch (o.kind) {
    case 'title': return <Title o={o} />;
    case 'era': return <Era o={o} />;
    case 'quote': return <Quote o={o} />;
    case 'kicker': return <Kicker o={o} />;
    case 'stat': return <Stat o={o} />;
    case 'callout': return <Callout o={o} />;
    case 'note': return <Note o={o} />;
    case 'head': return <Head o={o} />;
    case 'bumper': return <Bumper o={o} />;
    case 'cite': return <Cite o={o} />;
    case 'black': return <AbsoluteFill style={{ background: '#000' }} />;
    case 'flash': return <Flash o={o} />;
    case 'guide': return <Guide o={o} />;
    case 'tvoff': return <TvOff o={o} />;
    case 'counter': return <Counter o={o} />;
    default: return null;
  }
};

/** Film grain: animated SVG turbulence, seed per frame, very low strength. */
export const Grain: React.FC<{ strength?: number }> = ({ strength = 0.15 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity: strength, mixBlendMode: 'overlay', pointerEvents: 'none' }}>
      <svg width={W} height={H}>
        <filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={f % 24} stitchTiles="stitch" /><feColorMatrix type="saturate" values="0" /></filter>
        <rect width={W} height={H} filter="url(#g)" />
      </svg>
    </AbsoluteFill>
  );
};

/** Vignette that gives the 4:3 frame a soft CRT-glass edge without bending pixels. */
export const Vignette: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: 'none', background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 62%, rgba(0,0,0,.38) 100%)' }} />
);
