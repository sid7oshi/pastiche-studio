import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame } from 'remotion';
import { FPS, POSTER, S, T, DURATION, WORDS, FLASHES, BREATHS } from './timing';
import { C, boil } from '../lib';
import { CaptionTrack, buildChunks } from '../ui';
import { HostRig, HOOK, OUT, Place, Expr } from '../Host';
import { ScenesEp03, MANGLIK_HOUSES } from './scenes';
import { Mix, type Cue } from '../mix';
import env from './envelope.json';

const BOUNDS = Object.values(S).sort((a, b) => a - b);
const SAMPLES = 3; // motion-blur samples across a 180° shutter of each held drawing
const TOTAL = Math.round(DURATION * FPS);

const useFonts = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    const faces = [
      new FontFace('Anton', `url(${staticFile('fonts/Anton-Regular.ttf')})`),
      new FontFace('Prata', `url(${staticFile('fonts/Prata-Regular.ttf')})`),
      new FontFace('Manrope', `url(${staticFile('fonts/Manrope-VariableFont_wght.ttf')})`, { weight: '200 800' }),
      new FontFace('Inter', `url(${staticFile('fonts/Inter-Variable.ttf')})`, { weight: '100 900' }),
    ];
    Promise.all(faces.map((f) => f.load())).then((loaded) => {
      loaded.forEach((f) => document.fonts.add(f));
      continueRender(handle);
    });
  }, [handle]);
};

/* ---------------- host: only the verdict and the outro (Gato's art direction) ---------------- */
const OFF = 1940;
const PLACES: Place[] = [
  [0, HOOK[0], OFF, HOOK[2]], [S.verdict - 0.01, HOOK[0], OFF, HOOK[2]], [S.verdict + 0.3, ...HOOK], [S.outro - 0.01, ...HOOK],
  [S.outro, OUT[0], OFF, OUT[2]], [S.outro + 0.4, ...OUT],
];
const exprAt = (t: number): Expr => {
  if (t >= S.verdict && t < T.marriage) return 'thinking';
  if (t >= T.marriage && t < T.it) return 'smile';
  if (t >= T.it && t < S.outro) return 'doubt';
  if (t >= S.question) return 'thinking';
  return 'smile';
};

/* ---------------- captions ---------------- */
const CHUNKS = buildChunks(WORDS);
// matched against the caption word with .,?!:… stripped
const KEY = /^(half|cursed|maths|mars|twelve|five|42%|six|tree|2023|manglik|stayed|200|coin|toss|52 lakh|planets|verdict|cancel|knock-on|kundli|rejected)$/;
/** red key words, except over the red washes (CURSED, CANCEL) where red-on-red vanishes: there they go yellow */
const onRedWash = (t: number) => (t >= S.cursed && t < S.maths) || (t >= S.cancel && t < S.outro);
const keyColorAt = (t: number) => (w: string) => (onRedWash(t) ? C.yellow : /^(cursed|manglik|stayed|cancel|rejected)$/.test(w) ? '#FF6B5E' : undefined);
const capBox = (t: number): [number, number] => {
  if (t >= S.verdict && t < S.outro) return [50, 470]; // host bottom-right
  if (t >= S.outro) return [400, 40]; // host bottom-left
  return [70, 70];
};

/* ---------------- camera: screen shake on the hits (alternates per drawing) ---------------- */
const SHAKES: [number, number][] = [[T.cursed, 10], [T.half2, 7], [T.stayed, 9], [T.verdict, 6], [T.cancel, 12]];
const shakeAt = (t: number) => SHAKES.reduce((a, [t0, amp]) => (t >= t0 && t < t0 + 0.2 ? Math.max(a, amp * (1 - (t - t0) / 0.2)) : a), 0);

/** EP03 texture: half the grain of EP02 (Gato: "a bit of grain but not too much"), faint CRT lines. */
const Texture3: React.FC<{ step: number }> = ({ step }) => {
  const g = Math.floor(Math.abs(Math.sin(step * 91.7) * 1000) % 6);
  return (
    <>
      <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 55%, rgba(4,8,30,0.4) 100%)' }} />
      <Img src={staticFile(`img/grain_${g}.png`)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', mixBlendMode: 'overlay', opacity: 0.3 }} />
      <Img src={staticFile(`img/dust_${step % 3}.png`)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', opacity: 0.28 }} />
      <div style={{ position: 'absolute', inset: 0, opacity: 0.06, backgroundImage: 'repeating-linear-gradient(0deg, #000 0px, #000 1px, transparent 1px, transparent 4px)' }} />
    </>
  );
};

const Frame: React.FC<{ t: number; step: number }> = ({ t, step }) => (
  <AbsoluteFill>
    <Img src={staticFile('img/bg.jpg')} style={{ position: 'absolute', inset: -20, width: 1120, height: 1960, transform: `scale(${1.02 + 0.015 * Math.sin(t * 0.15)})` }} />
    <ScenesEp03 t={t} step={step} />
    <HostRig t={t} step={step} places={PLACES} exprAt={exprAt} env={env as number[]} words={WORDS} nodAt={T.marriage} />
  </AbsoluteFill>
);

export const VideoEp03: React.FC = () => {
  useFonts();
  const frame = useCurrentFrame();
  const fq = Math.floor(frame / POSTER) * POSTER; // posterize time: 15 drawings per second
  const step = fq / POSTER;
  const tq = fq / FPS;
  const lastCut = BOUNDS.filter((b) => b <= tq + 1e-6).pop() ?? 0;
  const weave = boil(step, 999, 0.7);
  const sh = shakeAt(tq);
  const flash = FLASHES.some((f) => frame >= Math.round(f * FPS) && frame < Math.round(f * FPS) + 2);
  const breath = BREATHS.some((b) => frame >= Math.round(b * FPS) && frame < Math.round(b * FPS) + 2);
  return (
    <AbsoluteFill style={{ backgroundColor: '#123a8a', overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translate(${weave.x + (step % 2 ? sh : -sh)}px, ${weave.y + (step % 2 ? -sh : sh) * 0.5}px)` }}>
        {Array.from({ length: SAMPLES }, (_, j) => {
          const ts = Math.max(lastCut, tq - (j * (1 / FPS)) / (SAMPLES - 1));
          return (
            <AbsoluteFill key={j} style={{ opacity: 1 / (j + 1) }}>
              <Frame t={ts} step={step} />
            </AbsoluteFill>
          );
        })}
        <CaptionTrack t={tq} step={step} chunks={CHUNKS} keyRe={KEY} box={capBox} keyColor={keyColorAt(tq)} />
      </AbsoluteFill>
      <Texture3 step={step} />
      {/* MMH negative flash at half strength (feedback: flashes <= 0.5), and a 2-frame black breath before hard pivots */}
      {flash && <AbsoluteFill style={{ background: '#fff', mixBlendMode: 'difference', opacity: 0.5 }} />}
      {breath && <AbsoluteFill style={{ background: '#05070f' }} />}
      <Mix vo="audio/ep03_vo.wav" bed="audio/ep03_bed.mp3" bedFrom={0} env={env as number[]} total={TOTAL} cues={CUES} duck={DUCK} />
    </AbsoluteFill>
  );
};

/* ---------------- sound: a sound on every element (MMH density), bed ducked under every word ---------------- */
const DUCK = {
  fps: FPS, underSpeech: 20, underGaps: 11, fadeIn: 0.3, fadeOut: 1.4,
  // music cuts out for the two hardest pivots, then slams back in
  drops: [[S.yet, T.l52 - 0.04], [T.it - 0.06, T.thats - 0.12]] as [number, number][],
};
const ticks = (t0: number, n: number, gap: number, name = 'tick-1', v = 0.22): Cue[] => Array.from({ length: n }, (_, i) => [t0 + i * gap, name, v]);
const CUES: Cue[] = [
  // hook
  [T.half - 0.02, 'whoosh-cine', 0.5], [T.half, 'impact-2', 0.32], [T.half + 0.03, 'shutter-1', 0.3], [T.india, 'whoosh-cine', 0.38],
  [T.cursed - 0.02, 'cinematic-cine-hit', 0.5], [T.cursed, 'cc0-glitch-hit', 0.32],
  [S.maths, 'cinematic-heartbeat', 0.5], ...ticks(T.by, 9, 1 / 11),
  // mars + chart
  [T.mars - 0.02, 'impact-1', 0.38], [T.mars, 'whoosh-1', 0.28], [T.mars + 0.32, 'whoosh-cine', 0.28],
  [S.chart, 'cc0-paper-flip', 0.45], [T.twelve, 'marker-scribble', 0.4], ...ticks(T.houses, 12, 0.045, 'tick-1', 0.18), [T.kundli + 0.2, 'pop-3', 0.4],
  [T.five, 'impact-2', 0.28], ...MANGLIK_HOUSES.map((_, i): Cue => [T.five + 0.05 + i * 0.13, 'wood-hit', 0.42]),
  [S.p42, 'cinematic-deep-boom', 0.32], ...ticks(T.p42, 9, 0.06), [T.everyone, 'whoosh-cine', 0.28],
  [S.six, 'cc0-paper-flip', 0.35], [T.six + 0.05, 'wood-hit', 0.5], [T.half2 - 0.03, 'impact-1', 0.42], [T.half2 - 0.02, 'whoosh-2', 0.28],
  // the fix
  [S.fix, 'cc0-paper-flip', 0.4], ...ticks(T.fix - 0.12, 8, 1 / 14), [T.marry, 'whoosh-cine', 0.3],
  [T.tree - 0.02, 'impact-2', 0.38], [T.tree, 'shutter-1', 0.28], [T.tree + 0.08, 'whoosh-cine', 0.2], [T.tree + 0.2, 'pop-1', 0.3],
  // case file
  [S.court, 'tech-glitch-2', 0.38], [S.court + 0.12, 'tech-notification-2', 0.28], [T.high - 0.08, 'cc0-paper-flip', 0.45],
  ...[T.court + 0.1, T.university, T.university + 0.15, T.woman, T.couldnt, T.manglik].map((t): Cue => [t, 'tick-1', 0.3]),
  [T.astrologers, 'tech-notification-2', 0.34], [T.astrologers + 0.18, 'click-1', 0.3],
  [T.manglik + 0.05, 'tech-ui-error', 0.34], [T.manglik + 0.08, 'cc0-dark-sting', 0.26],
  [S.supreme, 'whoosh-1', 0.34], [S.supreme + 0.03, 'shutter-1', 0.32],
  [T.stayed - 0.02, 'cinematic-cine-hit', 0.55], [T.stayed, 'cc0-glitch-hit', 0.3],
  // the pune test
  [S.pune, 'whoosh-2', 0.3], [T.pune, 'pop-2', 0.4], [T.c200 - 0.05, 'cc0-paper-riffle', 0.5], [S.sort + 0.05, 'send-swoosh', 0.34],
  [T.bright, 'pop-3', 0.35], [T.intellectual, 'pop-3', 0.35],
  [S.coin, 'whoosh-cine', 0.32], [T.coin - 0.25, 'cc0-whoosh-reverse', 0.3], [T.toss + 0.45, 'ding-1', 0.3], [T.toss + 0.1, 'marker-scribble', 0.3],
  // weddings
  [T.yet - 0.02, 'cinematic-heartbeat', 0.5], [T.l52 - 0.03, 'cinematic-deep-boom', 0.42], ...ticks(T.l52, 10, 0.06),
  [T.l52 + 0.08, 'shutter-1', 0.3], [T.weddings - 0.02, 'impact-2', 0.4],
  [S.squeeze, 'cc0-paper-riffle', 0.4], ...ticks(S.squeeze + 0.5, 8, 0.12, 'pop-2', 0.18), [T.planets, 'tech-notification-2', 0.28],
  [S.verdict - 2.05, 'cc0-riser-short', 0.14],
  // verdict
  [T.verdict - 0.02, 'cinematic-cine-hit', 0.45], [T.mars2 - 0.12, 'cc0-paper-flip', 0.35],
  ...[T.mars2, T.mars2 + 0.3, T.ruin, T.ruin + 0.15, T.marriage].map((t): Cue => [t, 'pop-1', 0.16]),
  [T.it - 0.02, 'cinematic-heartbeat', 0.42], [T.cancel - 0.02, 'cinematic-cine-hit', 0.5], [T.cancel, 'cc0-glitch-hit', 0.34],
  // outro
  [S.outro, 'cc0-paper-riffle', 0.35], [T.knockon - 0.05, 'whoosh-cine', 0.3],
  ...Array.from({ length: 7 }, (_, i): Cue => [T.thats + 0.36 + i * 0.07, 'wood-hit', 0.18]),
  [S.question, 'cc0-paper-flip', 0.4], [T.kundli2, 'pop-3', 0.38], [T.rejected + 0.1, 'pop-3', 0.38],
  // a clack on every hard cut so cuts land on transients
  ...[S.cursed, S.mars, S.chart, S.p42, S.six, S.fix, S.tree, S.court, S.supreme, S.pune, S.coin, S.weddings, S.squeeze, S.verdict, S.cancel, S.outro, S.question]
    .map((t): Cue => [t, 'wood-hit', 0.3]),
];
export const _unused = { C };
