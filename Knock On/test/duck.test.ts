// Run: /opt/homebrew/bin/node --test test/duck.test.ts   (Node 24 strips the types)
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { duckCurve, sfxTrim, dbToGain } from '../src/duck.ts';

const FPS = 30;
// 1 s silence, 2 s speech, 1.5 s pause, 1 s speech, 1 s silence
const env = [...Array(30).fill(0), ...Array(60).fill(0.5), ...Array(45).fill(0), ...Array(30).fill(0.5), ...Array(30).fill(0)];
const c = duckCurve(env, env.length, { fps: FPS });

test('bed is ~20 LU under while he speaks', () => {
  for (const f of [45, 60, 80, 150]) assert.ok(c[f] > 19.5, `frame ${f}: ${c[f]}`);
});
test('lookahead: already ducking before the first syllable', () => {
  assert.ok(c[29] > 12, `frame 29: ${c[29]}`);
});
test('hold: no pumping in a 0.2 s gap between words', () => {
  const e2 = [...Array(30).fill(0.5), ...Array(6).fill(0), ...Array(30).fill(0.5)];
  const c2 = duckCurve(e2, e2.length, { fps: FPS });
  assert.ok(Math.min(...c2.slice(20, 50)) > 19.5);
});
test('release: comes back up smoothly in a real pause, and never overshoots', () => {
  assert.ok(c[125] < 14 && c[125] > 11, `frame 125: ${c[125]}`);
  assert.ok(c.every((v) => v >= 11 - 1e-9 && v <= 20 + 1e-9));
  for (let f = 1; f < c.length; f++) assert.ok(Math.abs(c[f] - c[f - 1]) < 4, `jump at ${f}`);
});
test('sfx trim: full level in silence, -6 dB under loud speech', () => {
  assert.equal(sfxTrim(env, 0), 1);
  assert.ok(Math.abs(sfxTrim(env, 50) - dbToGain(-6)) < 1e-9);
});

test('sfx trim depth is configurable (mix uses 10 dB)', () => {
  assert.ok(Math.abs(sfxTrim(env, 50, 10) - dbToGain(-10)) < 1e-9);
});
