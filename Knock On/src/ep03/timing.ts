// EP03 "Half of India is cursed. By maths." · every beat time comes from the Hartley take-A alignment (src/ep03/words.json).
import wordsRaw from './words.json';
export const FPS = 30;
export const POSTER = 2; // 15 drawings per second, same as EP01 v2 / EP02
type Word = { w: string; s: number; e: number };
export const WORDS: Word[] = wordsRaw as Word[];
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9₹%]/g, '');
/** start time of the nth (1-based) occurrence of word; fallback if the VO changes */
export const W = (word: string, n = 1, fallback = 0) => {
  let k = 0;
  for (const w of WORDS) if (norm(w.w) === norm(word) && ++k === n) return w.s;
  return fallback;
};
/** end time of the nth occurrence */
export const WE = (word: string, n = 1, fallback = 0) => {
  let k = 0;
  for (const w of WORDS) if (norm(w.w) === norm(word) && ++k === n) return w.e;
  return fallback;
};
const lastEnd = WORDS[WORDS.length - 1].e;
export const DURATION = Math.round((lastEnd + 2.3) * FPS) / FPS;

export const T = {
  half: W('half', 1, 0.16), india: W('india', 1, 0.72), cursed: W('cursed', 1, 1.44), by: W('by', 1, 2.56), maths: W('maths', 1, 2.88),
  mars: W('mars', 1, 3.88), twelve: W('twelve', 1, 4.96), houses: W('houses', 1, 5.24), kundli: W('kundli', 1, 5.96),
  five: W('five', 1, 6.72), bad: W('bad', 1, 7.52), p42: W('42%', 1, 8.4), everyone: W('everyone', 1, 9.44),
  some: W('some', 1, 10.2), six: W('six', 1, 11.28), half2: W('half', 2, 12.4),
  fix: W('fix', 1, 13.32), marry: W('marry', 1, 13.9), tree: W('tree', 1, 14.36), first: W('first', 1, 14.7),
  y2023: W('2023', 1, 15.52), high: W('high', 1, 16.72), court: W('court', 1, 16.96), university: W("university's", 1, 17.68),
  astrologers: W('astrologers', 1, 18.4), woman: W("woman's", 1, 19.48), chart: W('chart', 1, 19.92),
  man: W('man', 1, 20.6), couldnt: W("couldn't", 1, 21.2), manglik: W('manglik', 1, 22.48),
  supreme: W('supreme', 1, 23.48), stayed: W('stayed', 1, 24.16),
  pune: W('pune', 1, 25.24), astrologers2: W('astrologers', 2, 25.92), sortw: W('sort', 1, 26.8), c200: W('200', 1, 27.12), charts: W('charts', 1, 27.6),
  bright: W('bright', 1, 28.68), kids: W('kids', 1, 29.5), intellectual: W('intellectual', 1, 30.04),
  no: W('no', 1, 31.4), coin: W('coin', 1, 32.24), toss: W('toss', 1, 32.48),
  yet: W('yet', 1, 33.2), season: W('season', 1, 33.6), l52: W('52 lakh', 1, 34.24), weddings: W('weddings', 1, 35.28),
  squeeze: W('squeeze', 1, 35.9), planets: W('planets', 1, 36.96),
  verdict: W('verdict', 1, 38.08), mars2: W('mars', 2, 38.92), ruin: W('ruin', 1, 39.3), marriage: W('marriage', 1, 39.84),
  it: W('it', 2, 40.64), cancel: W('cancel', 1, 41.32), one: W('one', 2, 41.7),
  thats: W("that's", 3, 42.16), knockon: W('knock-on', 1, 42.48), would: W('would', 1, 43.6), kundli2: W('kundli', 2, 44.69),
  rejected: W('rejected', 1, 44.96),
};
// scene boundaries: hard cuts land just before the first word of each scene (MMH: cut on the word)
export const S = {
  hook: 0, cursed: T.cursed - 0.07, maths: T.by - 0.1, mars: T.mars - 0.1, chart: T.twelve - 0.12, p42: T.p42 - 0.1,
  six: T.some - 0.1, fix: T.fix - 0.25, tree: T.tree - 0.08, court: T.y2023 - 0.2, manglik: T.manglik - 0.1, supreme: T.supreme - 0.08,
  pune: T.pune - 0.2, sort: T.bright - 0.1, coin: T.no - 0.1, yet: T.yet - 0.12, weddings: T.l52 - 0.1, squeeze: T.squeeze - 0.1,
  verdict: T.verdict - 0.2, cancel: T.it - 0.1, outro: T.thats - 0.12, question: T.would - 0.1, end: DURATION,
};
// the chain: one domino tips per link (houses → tree → court → test → weddings → cancelled)
export const TIPS = [T.bad, T.tree + 0.3, T.stayed + 0.2, T.toss + 0.2, T.weddings + 0.3, T.cancel + 0.2];
// MMH negative flashes (2 frames, half strength): only on the three biggest turns
export const FLASHES = [T.cursed, T.stayed, T.cancel];
// one-frame black "breath" before the hardest pivots
export const BREATHS = [S.maths, S.yet];
