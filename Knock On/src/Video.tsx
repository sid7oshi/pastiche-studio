import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Audio, Img, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { FPS, POSTER, S, T, TIPS, DURATION } from './timing';
import { boil } from './lib';
import { Tracker, Captions, Texture } from './ui';
import { Scenes } from './scenes';
import { MapLayer } from './MapLayer';
import { Host } from './Host';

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

/** One full drawing of the frame at time t (everything except the texture pass). */
const Frame: React.FC<{ t: number; step: number }> = ({ t, step }) => (
  <AbsoluteFill>
    <Img src={staticFile('img/bg.jpg')} style={{ position: 'absolute', inset: -20, width: 1120, height: 1960, transform: `scale(${1.02 + 0.015 * Math.sin(t * 0.15)})` }} />
    <MapLayer t={t} step={step} />
    <Host t={t} step={step} />
    <Scenes t={t} step={step} />
    <Tracker t={t} step={step} visible={t >= S.dc && t < S.outro} />
  </AbsoluteFill>
);

export const Video: React.FC = () => {
  useFonts();
  const frame = useCurrentFrame();
  const fq = Math.floor(frame / POSTER) * POSTER; // posterize time: 15 drawings per second (v2: 25% smoother than 12)
  const step = fq / POSTER;
  const tq = fq / FPS;
  const lastCut = BOUNDS.filter((b) => b <= tq + 1e-6).pop() ?? 0;
  const weave = boil(step, 999, 0.7);
  // camera shake on the verdict stamp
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
        <Captions t={tq} step={step} />
      </AbsoluteFill>
      <Texture step={step} />
      <SoundMix />
    </AbsoluteFill>
  );
};

/* ---------------- sound ---------------- */
type Cue = [number, string, number];
const CUES: Cue[] = [
  [0.1, 'whoosh-2', 0.35], [T.cost, 'pop-1', 0.5], [T.more - 0.05, 'marker-scribble', 0.4], [T.chatgpt, 'impact-1', 0.35], [T.chatgpt, 'cc0-paper-flip', 0.6],
  [S.fake, 'send-swoosh', 0.25], [T.knock, 'cc0-paper-riffle', 0.5], [T.domino, 'wood-hit', 0.5],
  [S.dc, 'shutter-1', 0.35], [S.dc, 'cc0-paper-flip', 0.5], [T.datac, 'pop-3', 0.45], [T.memchips - 0.05, 'cc0-paper-flip', 0.5], [T.memchips + 0.15, 'marker-scribble', 0.35],
  [S.map, 'whoosh-1', 0.35], [T.nine, 'pop-1', 0.45], [T.three - 0.15, 'pop-3', 0.4], [T.three + 0.05, 'pop-3', 0.4], [T.companies, 'pop-1', 0.45],
  [S.fab, 'whoosh-2', 0.4], [T.factories, 'cc0-paper-flip', 0.5], [T.phones2, 'click-1', 0.4], [T.ai3, 'pop-3', 0.4], [T.ai3 + 0.3, 'kaching-1', 0.3], [T.money, 'marker-scribble', 0.35],
  [S.dram, 'cc0-paper-riffle', 0.4], [T.scarce + 0.05, 'pop-2', 0.5], [T.scarce + 0.18, 'pop-2', 0.5], [T.scarce + 0.31, 'pop-2', 0.5], [T.scarce + 0.44, 'pop-2', 0.5],
  [T.jumped - 0.1, 'cc0-paper-flip', 0.5], [T.jumped + 0.15, 'tick-1', 0.4], [T.fifty, 'marker-scribble', 0.35],
  [S.india, 'whoosh-1', 0.35], [T.india2, 'pop-1', 0.45], [T.rose, 'tick-1', 0.4], [T.budget, 'cc0-paper-flip', 0.5], [T.t32, 'impact-1', 0.25],
  [T.mostly, 'impact-1', 0.55], [T.not, 'pop-3', 0.4], [T.whole - 0.15, 'pop-3', 0.4], [T.plus, 'pop-3', 0.4],
  [S.outro, 'cc0-paper-riffle', 0.4], [T.follow, 'send-swoosh', 0.3],
  ...TIPS.map((t): Cue => [t + 0.2, 'wood-hit', 0.55]),
  // a domino clack on every hard cut: the cut lands on a transient (stylebook: cuts on hits ≥ 2× chance)
  ...[S.fake, S.dc, S.map, S.fab, S.dram, S.india, S.verdict, S.outro].map((t): Cue => [t, 'wood-hit', 0.45]),
  ...'KNOCKON'.split('').map((_, i): Cue => [S.outro + 0.3 + i * 0.07, 'wood-hit', 0.28]),
];

const SoundMix: React.FC = () => {
  const total = Math.round(DURATION * FPS);
  return (
    <>
      <Audio src={staticFile('audio/vo.wav')} volume={1} />
      <Audio src={staticFile('audio/music.mp3')} startFrom={Math.round(2 * FPS)}
        volume={(f) => {
          const t = f / FPS;
          // bed sits under the voice; breathes on the held beat before the verdict; fades out at the end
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
