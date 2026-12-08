/**
 * KNOCK-ON sound mix: VO on top, a music bed that DUCKS under the voice, SFX that never mask a word.
 *
 * Why this exists (Gato, EP02 note): "the bg sound was a bit louder and audio ducking was not done properly".
 * Measured: the EP02 bed sat ~6 LU under the VO with a constant gain. Broadcast practice for a bed under
 * speech is 18–22 LU under. So levels here are COMPUTED from measured loudness, not typed in by ear:
 *
 *   bed gain (dB) = (VO LUFS − LU-under) − bed LUFS        (levels from src/audio_levels.json)
 *
 * and the LU-under value is driven per frame by the VO envelope (sidechain-style): lookahead so the bed
 * dips before the first syllable, hold so it doesn't pump between words, attack/release smoothing in dB.
 * Verify every render with `python3 vo/check_mix.py` (renders stems, measures, fails if the bed is too hot).
 */
import React, { useMemo } from 'react';
import { Audio, Sequence, getInputProps, staticFile } from 'remotion';
import LEVELS from './audio_levels.json';
import { dbToGain, duckCurve, sfxTrim, type DuckOpts } from './duck';
export { dbToGain, duckCurve, sfxTrim, type DuckOpts };

export type Stem = 'all' | 'vo' | 'bed' | 'sfx';
/** Render one stem only with `--props='{"stem":"bed"}'` (used by vo/check_mix.py). */
export const currentStem = (): Stem => ((getInputProps() as { stem?: Stem }).stem ?? 'all');

const lufsOf = (file: string): number => {
  const v = (LEVELS as Record<string, number>)[file];
  if (v === undefined) throw new Error(`No measured loudness for ${file}: run python3 vo/measure_levels.py`);
  return v;
};

/** Cue gain is RELATIVE TO THE VO: 1.0 = the SFX's loudest moment matches the VO's integrated loudness, 0.5 = −6 dB.
 *  Every SFX is first normalised by its measured max momentary loudness, so a gain means the same for every file. */
export type Cue = [number, string, number]; // [time s, file in public/audio without .wav, gain re VO]
const sfxNorm = (name: string, voL: number) => {
  const m = (LEVELS as Record<string, number>)[`audio/${name}.wav#M`];
  if (m === undefined) throw new Error(`No measured loudness for audio/${name}.wav: run python3 vo/measure_levels.py`);
  return dbToGain(Math.max(-30, Math.min(4, voL - m))); // never boost a tiny pop more than +4 dB
};

export const Mix: React.FC<{
  vo: string; bed: string; bedFrom?: number; env: number[]; total: number; cues: Cue[]; duck: DuckOpts;
}> = ({ vo, bed, bedFrom = 0, env, total, cues, duck }) => {
  const stem = currentStem();
  const { fps } = duck;
  const curve = useMemo(() => duckCurve(env, total, duck), [env, total, duck]);
  const voL = lufsOf(vo), bedL = lufsOf(bed);
  const fadeIn = Math.round((duck.fadeIn ?? 0.4) * fps), fadeOut = Math.round((duck.fadeOut ?? 1.2) * fps);
  const bedVol = (f: number) => {
    const t = f / fps;
    const drop = (duck.drops ?? []).reduce((g, [a, b]) => {
      const ramp = 3 / fps; // 3-frame ramps: a cut, not a click
      const inside = Math.min(Math.max((t - a) / ramp, 0), 1) * Math.min(Math.max((b - t) / ramp, 0), 1);
      return g * (1 - inside);
    }, 1);
    const edge = Math.min(1, f / Math.max(1, fadeIn), (total - f) / Math.max(1, fadeOut));
    return dbToGain(voL - curve[Math.min(f, total - 1)] - bedL) * drop * Math.max(0, edge);
  };
  return (
    <>
      {(stem === 'all' || stem === 'vo') && <Audio src={staticFile(vo)} volume={1} />}
      {(stem === 'all' || stem === 'bed') && <Audio src={staticFile(bed)} startFrom={Math.round(bedFrom * fps)} volume={bedVol} />}
      {(stem === 'all' || stem === 'sfx') && cues.map(([t, name, v], i) => {
        const from = Math.max(0, Math.round(t * fps));
        return (
          <Sequence key={i} from={from} durationInFrames={fps * 3} layout="none">
            <Audio src={staticFile(`audio/${name}.wav`)} volume={(f) => Math.min(1, v * sfxNorm(name, voL) * sfxTrim(env, from + f, 10))} />
          </Sequence>
        );
      })}
    </>
  );
};
