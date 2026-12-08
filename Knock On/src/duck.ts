/** Pure mix maths (no Remotion imports) so it can be unit-tested with plain Node: `npm run test:mix`. */
export const dbToGain = (db: number) => Math.pow(10, db / 20);
export type DuckOpts = {
  fps: number;
  underSpeech?: number; // LU the bed sits under the VO while he talks
  underGaps?: number;   // LU under the VO in real pauses (longer than `hold`)
  threshold?: number;   // envelope value that counts as speech (envelope is 0..1 per frame)
  lookahead?: number;   // s: start ducking before the syllable
  hold?: number;        // s: stay ducked through short gaps between words
  attack?: number;      // s: time constant going down
  release?: number;     // s: time constant coming back up
  fadeIn?: number;      // s
  fadeOut?: number;     // s
  /** windows where the bed drops out completely (a "music cut" for a punchline): [t0, t1] in s */
  drops?: [number, number][];
};

/** Per-frame LU-under-VO for the bed (positive numbers = quieter). Exported for tests and the checker. */
export function duckCurve(env: number[], total: number, o: DuckOpts): number[] {
  const { fps } = o;
  const under = o.underSpeech ?? 20, gaps = o.underGaps ?? 11, thr = o.threshold ?? 0.06;
  const look = Math.round((o.lookahead ?? 0.12) * fps), hold = Math.round((o.hold ?? 0.35) * fps);
  const aCoef = 1 - Math.exp(-1 / ((o.attack ?? 0.08) * fps));
  const rCoef = 1 - Math.exp(-1 / ((o.release ?? 0.45) * fps));
  const speaking: boolean[] = new Array(total).fill(false);
  for (let f = 0; f < total; f++) {
    if ((env[f] ?? 0) > thr) for (let k = Math.max(0, f - look); k <= Math.min(total - 1, f + hold); k++) speaking[k] = true;
  }
  const out: number[] = new Array(total);
  let cur = gaps;
  for (let f = 0; f < total; f++) {
    const target = speaking[f] ? under : gaps;
    cur += (target - cur) * (target > cur ? aCoef : rCoef); // more LU-under = ducking down = attack
    out[f] = cur;
  }
  return out;
}

/** Envelope-weighted SFX trim: an SFX under a spoken word loses up to `maxDb`, so it never masks the line. */
export function sfxTrim(env: number[], f: number, maxDb = 6): number {
  // full depth as soon as he is voicing (envelope > ~0.15), looking 2 frames ahead so a hit never lands on a syllable onset
  const e = Math.max(env[f] ?? 0, env[f + 1] ?? 0, env[f + 2] ?? 0);
  return dbToGain(-maxDb * Math.min(1, e / 0.15));
}

