// EP02 "Did GTA 6 cause a $1 billion sick day?" · all beat times come from the take-B word alignment (src/ep02/words.json).
import wordsRaw from './words.json';
export const FPS = 30;
export const POSTER = 2; // 15 drawings per second, same as EP01 v2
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
export const DURATION = Math.min(50, Math.max(48.5, lastEnd + 1.9));

export const T = {
  video: W('video', 1, 0.48), game: W('game', 1, 0.88), cost: W('cost', 1, 1.88), billion: W('billion', 1, 2.88), apparently: W('apparently', 1, 4.72),
  m15: W('1.5 million', 1, 5.6), sick: W('sick', 1, 7.6), gta: W('gta', 1, 8.08), knock: W('knock', 1, 9.76), down: W('down', 1, 10.08),
  that: W('that', 1, 10.72), first: W('first', 1, 11.44), spanish: W('spanish', 1, 12.24), article: W('article', 1, 13.04), source: W('source', 1, 14.32), number: W('number', 1, 14.8),
  maths: W('maths', 1, 15.64), real: W('real', 1, 16.0), m15b: W('1.5 million', 2, 16.84), eight: W('8 hours', 1, 18.8), d83: W('$83', 1, 19.92), b1: W('1 billion', 1, 21.68),
  but: W('but', 1, 22.627), normal: W('normal', 1, 23.04), m39: W('3.9 million', 1, 23.76), americans: W('americans', 1, 25.16), off: W('off', 1, 26.16),
  economists: W('economists', 1, 27.04), gamers: W('gamers', 1, 28.16), lose: W('lose', 1, 28.92), moved: W('moved', 1, 30.08),
  meanwhile: W('meanwhile', 1, 31.22), gta2: W('gta', 2, 31.52), b379: W('$3.79 billion', 1, 32.64), oneday: W('day', 3, 35.68),
  so: W('so', 1, 36.68), did: W('did', 1, 37.2), sickday: W('day', 4, 39.6), mostly: W('mostly', 1, 40.4), falseW: W('false', 1, 40.8),
  money: W('money', 1, 41.6), vanish: W('vanish', 1, 42.08), changed: W('changed', 1, 43.04),
  thats: W("that's", 1, 43.92), knockon: W('knock-on', 1, 44.36), follow: W('follow', 1, 45.48), chain: W('chain', 1, 46.56),
};
// scene boundaries: hard cuts land just before the first word of each scene
export const S = {
  hook: 0, fake: T.m15 - 0.12, origin: T.that - 0.12, maths: T.maths - 0.14, normal: T.normal - 0.12, // hold the circled maths through "But on a"
  twist: T.meanwhile - 0.12, verdict: T.so - 0.25, outro: T.thats - 0.2, end: DURATION,
};
// a domino tips each time a link of the claim is tested
export const TIPS = [T.number + 0.1, T.b1 + 0.55, T.off, T.moved + 0.25, T.b379 + 0.9, T.mostly];
