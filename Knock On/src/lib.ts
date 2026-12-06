// Shared motion helpers: posterized time, boil, easing, keyframes.
export const C = {
  paper: '#F2EDE4', ink: '#141414', yellow: '#FFE14D', red: '#E8372C', blue: '#2B59C3',
  navy: '#0B1A4A', shadow: 'rgba(6,14,48,0.42)',
};
/** snap a motion-blur sample to its held drawing (numbers must not smear) */
export const snap = (t: number) => Math.round((t + 1 / 60) * 15) / 15;
export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export const easeInOut = (p: number) => (p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2);
export const easeOut = (p: number) => 1 - Math.pow(1 - p, 3);
export const easeIn = (p: number) => p * p * p;
export const backOut = (p: number, s = 1.9) => 1 + (s + 1) * Math.pow(p - 1, 3) + s * Math.pow(p - 1, 2);
/** 0..1 progress of a window starting at t0 lasting dur seconds */
export const prog = (t: number, t0: number, dur: number) => clamp((t - t0) / dur);
/** overshooting pop-in 0..~1.08..1 */
export const pop = (t: number, t0: number, dur = 0.42) => (t < t0 ? 0 : backOut(prog(t, t0, dur)));
/** piecewise keyframes [[time, value], ...] with ease-in-out */
export const kf = (t: number, keys: [number, number][], ease = easeInOut) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [t1, v1] = keys[i];
    const [t0, v0] = keys[i - 1];
    if (t <= t1) return lerp(v0, v1, ease(clamp((t - t0) / (t1 - t0 || 1))));
  }
  return keys[keys.length - 1][1];
};
// deterministic hash noise
export const rand = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
/** Hand-drawn line boil: a new tiny offset every held drawing (12 fps). */
export const boil = (step: number, seed: number, amp = 1.4) => ({
  x: (rand(step * 7.13 + seed) - 0.5) * 2 * amp,
  y: (rand(step * 3.71 + seed * 1.7) - 0.5) * 2 * amp,
  r: (rand(step * 5.19 + seed * 2.3) - 0.5) * 0.5 * amp,
});
export const boilT = (step: number, seed: number, amp = 1.4) => {
  const b = boil(step, seed, amp);
  return `translate(${b.x.toFixed(2)}px, ${b.y.toFixed(2)}px) rotate(${b.r.toFixed(3)}deg)`;
};
