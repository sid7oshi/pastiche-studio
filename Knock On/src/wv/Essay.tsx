import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Audio, Sequence, cancelRender, continueRender, delayRender, getInputProps, interpolate, staticFile } from 'remotion';
import { Grain, Overlay, Shot, SourceTag, Vignette, loadFonts, type Ov, type ShotT } from './kit';

/** Audio clip: gain points [[t (s, relative to clip start), dB], ...] are interpolated linearly. */
export type Aud = { t: number; d: number; src: string; in: number; pts: [number, number][]; stem: 'vo' | 'sync' | 'bed' | 'sfx' };
export type TL = { fps: number; dur: number; shots: ShotT[]; overlays: Ov[]; audio: Aud[] };

const db = (x: number) => (x <= -90 ? 0 : Math.pow(10, x / 20));

export const Essay: React.FC<{ tl: TL }> = ({ tl }) => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => { loadFonts().then(() => continueRender(h)).catch((e) => cancelRender(e)); }, [h]);
  const { fps } = tl;
  const stem = (getInputProps() as { stem?: string }).stem ?? 'all';
  const fr = (s: number) => Math.round(s * fps);
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      {tl.shots.map((s, i) => (
        <Sequence key={`s${i}`} from={fr(s.t)} durationInFrames={Math.max(1, fr(s.t + s.d) - fr(s.t))} layout="none">
          <Shot s={s} />
        </Sequence>
      ))}
      <Vignette />
      {tl.shots.map((s, i) => (
        <Sequence key={`l${i}`} from={fr(s.t)} durationInFrames={Math.max(1, fr(s.t + s.d) - fr(s.t))} layout="none">
          <SourceTag s={s} />
        </Sequence>
      ))}
      {tl.overlays.map((o, i) => (
        <Sequence key={`o${i}`} from={fr(o.t)} durationInFrames={Math.max(1, fr(o.t + o.d) - fr(o.t))}>
          <Overlay o={o} />
        </Sequence>
      ))}
      <Grain strength={0.13} />
      {tl.audio.filter((a) => stem === 'all' || a.stem === stem).map((a, i) => (
        <Sequence key={`a${i}`} from={fr(a.t)} durationInFrames={Math.max(1, fr(a.t + a.d) - fr(a.t))} layout="none">
          <Audio src={staticFile(a.src)} trimBefore={Math.round(a.in * fps)}
            volume={(f) => db(interpolate(f / fps, a.pts.map((p) => p[0]), a.pts.map((p) => p[1]), { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }))} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
