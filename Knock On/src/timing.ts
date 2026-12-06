// All beat times come from the VO word timestamps (src/words.json), so a new VO re-times the edit.
import wordsRaw from './words.json';
export const FPS = 30;
export const POSTER = 2; // hold each drawing 2 frames = 15 fps "on twos" (v2: 25% less stutter than 12 fps)
type Word = { w: string; s: number; e: number };
export const WORDS: Word[] = wordsRaw as Word[];
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9₹%]/g, '');
/** start time of the nth (1-based) occurrence of word; fallback if the VO changes */
export const W = (word: string, n = 1, fallback = 0) => {
  let k = 0;
  for (const w of WORDS) if (norm(w.w) === norm(word) && ++k === n) return w.s;
  return fallback;
};
const lastEnd = WORDS[WORDS.length - 1].e;
// 45–50 s target: up to 1.9 s of outro after the last word, capped at 50 s
export const DURATION = Math.min(50, Math.max(48.5, lastEnd + 1.9));

export const T = {
  next: W('next', 1, 0.36), phone: W('phone', 1, 0.64), cost: W('cost', 1, 1.22), more: W('more', 1, 1.52),
  reason: W('reason', 1, 2.88), chatgpt: W('chatgpt', 1, 3.66),
  sounds: W('sounds', 1, 4.76), fake: W('fake', 1, 5.22), knock: W('knock', 1, 6.18), domino: W('domino', 1, 7.38),
  every: W('every', 1, 8.92), datac: W('data', 1, 10.58), memchips: W('memory', 1, 11.96),
  and2: W('and', 2, 13.1), nine: W('nine', 1, 13.72), three: W('three', 1, 15.94), companies: W('companies', 1, 16.22),
  same: W('same', 1, 17.28), factories: W('factories', 1, 17.8), phones2: W("phone's", 1, 18.94), but: W('but', 1, 19.98),
  ai3: W('ai', 2, 20.26), followed: W('followed', 1, 21.66), money: W('money', 1, 22.3),
  so1: W('so', 2, 22.98), scarce: W('scarce', 1, 24.28), jumped: W('jumped', 1, 25.76), fifty: W('50%', 1, 25.84),
  india: W('in', 4, 28.4), india2: W('india', 1, 29.02), rose: W('rose', 1, 30.34), sixteen: W('16%', 1, 30.0),
  budget: W('budget', 1, 33.28), up: W('up', 1, 34.32), t32: W('32', 1, 34.6),
  so3: W('so', 3, 35.6), did: W('did', 1, 36.28), costlier: W('costlier', 1, 37.76), mostly: W('mostly', 1, 38.5),
  not: W('not', 1, 39.54), whole: W('whole', 1, 41.22), plus: W('plus', 1, 42.2), rupee: W('rupee', 1, 42.94),
  thats: W("that's", 1, 43.56), knockon: W('knock-on', 1, 44.56), follow: W('follow', 1, 45.28), chain: W('chain', 1, 46.72),
};
// scene boundaries (hard cuts land just before the first word of the scene)
export const S = {
  hook: 0, fake: T.sounds - 0.12, dc: T.every - 0.14, map: T.and2 - 0.1, fab: T.same - 0.36,
  dram: T.so1 - 0.1, india: T.india - 0.12, verdict: T.so3 - 0.25, outro: T.thats - 0.2, end: DURATION,
};
export const TIPS = [S.map - 0.3, S.fab - 0.3, S.dram - 0.3, S.india - 0.3, S.verdict - 0.3, T.mostly];
