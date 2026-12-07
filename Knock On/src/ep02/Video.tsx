import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { FPS, POSTER, S, T, TIPS, DURATION, WORDS } from './timing';
import { C, boil, prog } from '../lib';
import { TrackerRow, CaptionTrack, buildChunks, Texture } from '../ui';
import { HostRig, HOOK, OUT, Place, Expr } from '../Host';
import { ScenesEp02, GREEN } from './scenes';
import { MapEp02 } from './MapEp02';
import env from './envelope.json';

const BOUNDS = Object.values(S).sort((a, b) => a - b);
const SAMPLES = 3; // motion-blur samples across a 180° shutter of each held drawing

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

/* ---------------- host ---------------- */
const PLACES: Place[] = [
  [0, HOOK[0], 1940, HOOK[2]], [0.15, HOOK[0], 1940, HOOK[2]], [0.55, ...HOOK], [T.knock - 0.2, ...HOOK], [T.knock + 0.2, HOOK[0], 1940, HOOK[2]],
  [S.verdict - 0.01, HOOK[0], 1940, HOOK[2]], [S.verdict + 0.35, ...HOOK], [S.outro - 0.01, ...HOOK],
  [S.outro, OUT[0], 1940, OUT[2]], [S.outro + 0.4, ...OUT],
];
const exprAt = (t: number): Expr => {
  if (t >= T.billion && t < T.billion + 0.75) return 'aha';
  if (t >= S.fake && t < T.knock - 0.2) return 'doubt';
  if (t >= S.verdict && t < T.mostly) return 'thinking';
  if (t >= T.mostly) return 'smile';
  return 'neutral';
};

/* ---------------- captions ---------------- */
const CHUNKS = buildChunks(WORDS);
// matched against the caption word with punctuation stripped (so 1.5 → 15, $3.79 → $379)
const KEY = /^(15 million|\$83|1 billion|39 million|\$379 billion|billion|gta|spanish|source|mostly|false|moved|knock-on|hands)$/;
const keyColor = (w: string) => (/^(15 million|false|source)$/.test(w) ? '#FF6B5E' : /^(\$379 billion|hands)$/.test(w) ? GREEN : undefined);
const capBox = (t: number): [number, number] => {
  if (t < T.knock + 0.2) return [50, 470]; // host bottom-right
  if (t >= S.verdict && t < S.outro) return [50, 470];
  if (t >= S.outro) return [400, 40]; // host bottom-left
  return [70, 70];
};

const Frame: React.FC<{ t: number; step: number }> = ({ t, step }) => (
  <AbsoluteFill>
    <Img src={staticFile('img/bg.jpg')} style={{ position: 'absolute', inset: -20, width: 1120, height: 1960, transform: `scale(${1.02 + 0.015 * Math.sin(t * 0.15)})` }} />
    <MapEp02 t={t} step={step} />
    <HostRig t={t} step={step} places={PLACES} exprAt={exprAt} env={env as number[]} words={WORDS} nodAt={T.mostly} leanUntil={S.fake} />
    <ScenesEp02 t={t} step={step} />
    <TrackerRow t={t} step={step} visible={t >= S.origin && t < S.outro} tips={TIPS} enterAt={S.origin} />
  </AbsoluteFill>
);

export const VideoEp02: React.FC = () => {
  useFonts();
  const frame = useCurrentFrame();
  const fq = Math.floor(frame / POSTER) * POSTER; // posterize time: 15 drawings per second
  const step = fq / POSTER;
  const tq = fq / FPS;
  const lastCut = BOUNDS.filter((b) => b <= tq + 1e-6).pop() ?? 0;
  const weave = boil(step, 999, 0.7);
  const shake = tq >= T.mostly && tq < T.mostly + 0.17 ? 9 : 0;
  return (
    <AbsoluteFill style={{ backgroundColor: '#123a8a', overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translate(${weave.x + (step % 2 ? shake : -shake)}px, ${weave.y}px)` }}>
        {Array.from({ length: SAMPLES }, (_, j) => {
          const ts = Math.max(lastCut, tq - (j * (1 / FPS)) / (SAMPLES - 1));
          return (
            <AbsoluteFill key={j} style={{ opacity: 1 / (j + 1) }}>
              <Frame t={ts} step={step} />
            </AbsoluteFill>
          );
        })}
        <CaptionTrack t={tq} step={step} chunks={CHUNKS} keyRe={KEY} box={capBox} keyColor={keyColor} />
      </AbsoluteFill>
      <Texture step={step} />
      <SoundMix />
    </AbsoluteFill>
  );
};

/* ---------------- sound (our SFX + bed only; never trailer audio) ---------------- */
type Cue = [number, string, number];
const CUES: Cue[] = [
  [0.1, 'whoosh-2', 0.35], [T.cost - 0.1, 'send-swoosh', 0.3], [T.billion, 'tick-1', 0.4], [T.billion + 0.5, 'tick-1', 0.35], [T.billion + 1.05, 'impact-1', 0.3],
  [T.apparently, 'impact-1', 0.4],
  [S.fake + 0.05, 'pop-1', 0.45], [T.knock, 'cc0-paper-riffle', 0.5],
  ...[0, 1, 2, 3, 4, 5].map((i): Cue => [T.knock + 0.05 + i * 0.07 + 0.2, 'wood-hit', 0.3]),
  [S.origin, 'whoosh-1', 0.35], [T.that + 0.1, 'pop-1', 0.4], [T.spanish, 'pop-3', 0.45], [T.spanish + 0.3, 'whoosh-2', 0.25],
  [T.article - 0.05, 'cc0-paper-flip', 0.55], [T.source - 0.05, 'marker-scribble', 0.4], [T.number, 'pop-2', 0.45],
  [S.maths + 0.05, 'cc0-paper-flip', 0.5], [T.m15b, 'tick-1', 0.4], [T.eight, 'tick-1', 0.4], [T.d83, 'tick-1', 0.4], [T.b1, 'pop-3', 0.45],
  [T.b1 + 0.35, 'marker-scribble', 0.45], [T.b1 + 0.6, 'pop-2', 0.4],
  [T.m39, 'click-1', 0.35], [T.m39 + 0.6, 'click-1', 0.3], [T.americans + 0.35, 'click-1', 0.35],
  [T.economists - 0.08, 'cc0-paper-flip', 0.5], [T.lose - 0.1, 'marker-scribble', 0.4], [T.moved - 0.05, 'send-swoosh', 0.3],
  [S.twist + 0.05, 'shutter-1', 0.35], [T.b379 - 0.05, 'kaching-1', 0.35], [T.oneday, 'impact-1', 0.35],
  [T.mostly, 'impact-1', 0.55], [T.falseW + 0.3, 'pop-3', 0.4], [T.money - 0.05, 'pop-3', 0.4], [T.changed, 'kaching-1', 0.3],
  [S.outro, 'cc0-paper-riffle', 0.4], [T.follow, 'send-swoosh', 0.3],
  ...TIPS.map((t): Cue => [t + 0.2, 'wood-hit', 0.55]),
  // a domino clack on every hard cut so cuts land on transients
  ...[S.fake, S.origin, S.maths, S.normal, S.twist, S.verdict, S.outro].map((t): Cue => [t, 'wood-hit', 0.45]),
  ...'KNOCKON'.split('').map((_, i): Cue => [S.outro + 0.3 + i * 0.07, 'wood-hit', 0.28]),
];

const SoundMix: React.FC = () => {
  const total = Math.round(DURATION * FPS);
  return (
    <>
      <Audio src={staticFile('audio/ep02_vo.wav')} volume={1} />
      <Audio src={staticFile('audio/music.mp3')} startFrom={Math.round(2 * FPS)}
        volume={(f) => {
          const t = f / FPS;
          const base = 0.14;
          const hold = t > S.verdict - 0.35 && t < S.verdict + 0.4 ? 0.45 : 1;
          return base * hold * interpolate(f, [0, 12, total - 36, total], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
        }} />
      {CUES.map(([t, name, v], i) => (
        <Sequence key={i} from={Math.max(0, Math.round(t * FPS))} durationInFrames={FPS * 3} layout="none">
          <Audio src={staticFile(`audio/${name}.wav`)} volume={v} />
        </Sequence>
      ))}
    </>
  );
};
export const _unused = { C, prog };
