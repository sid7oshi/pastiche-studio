#!/usr/bin/env node
// Build a two-track story edit in the open Premiere project from transcript/edit_v2.json.
//
// edit_v2.json: { "name": "...", "items": [ { "track": "V1"|"V2", "clip": "c07", "in": <frame>, "out": <frame, exclusive>,
//                 "at": <timeline frame>, "audio": true|false, "note": "..." } ] }
// V2 items are laid first WITHOUT audio — cutaways over the A-roll.
// V1 items are laid afterwards WITH their audio (A1) — the A-roll: her dialogue, which keeps playing under V2.
// Every time is passed as (frame + 0.25) / fps so Premiere lands on the intended frame whether it rounds or truncates.
//
// Usage: node scripts/build_v2.mjs [--replace <old sequence id>]
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';

const FPS_NUM = 24000, FPS_DEN = 1001;
const T = f => (f + 0.25) * FPS_DEN / FPS_NUM;
const fr = s => Math.round(s * FPS_NUM / FPS_DEN);
const ITEM = { c01: '000f4242', c02: '000f4243', c03: '000f4244', c04: '000f4245', c05: '000f4246', c06: '000f4247',
  c07: '000f4248', c08: '000f4249', c09: '000f424a', c10: '000f424b', c11: '000f424c', c12: '000f424d',
  // derived media (raw/derived/): c11 270.0–273.6 s at 50%, motion-interpolated, 170 frames
  s11: '000f4338' };

function pr(tool, args) {
  const out = execFileSync('/opt/homebrew/bin/node', ['scripts/pr.mjs', tool, JSON.stringify(args)],
    { stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 << 20 }).toString();
  return JSON.parse(out);
}

const edit = JSON.parse(fs.readFileSync('transcript/edit_v2.json', 'utf8'));
const items = edit.items;

// ---- sanity checks on the plan itself -------------------------------------------------
for (const t of ['V1', 'V2']) {
  const xs = items.filter(i => i.track === t).sort((a, b) => a.at - b.at);
  for (let k = 0; k < xs.length; k++) {
    if (xs[k].out <= xs[k].in) throw new Error(`${t} "${xs[k].note}": out <= in`);
    if (k && xs[k].at < xs[k - 1].at + (xs[k - 1].out - xs[k - 1].in))
      throw new Error(`${t} overlap: "${xs[k - 1].note}" and "${xs[k].note}"`);
  }
}

// ---- build ---------------------------------------------------------------------------
const rep = process.argv.indexOf('--replace');
if (rep > 0) console.log('delete old:', pr('delete_sequence', { sequenceId: process.argv[rep + 1] }).success);

const created = pr('create_sequence_from_clips', { projectItemId: ITEM.c11, name: edit.name });
const S = created.data.sequenceId;
console.log('sequence', edit.name, S);
pr('set_active_sequence', { sequenceId: S });
const before = pr('list_sequence_tracks', { sequenceId: S });
for (const c of [...before.videoTracks, ...before.audioTracks].flatMap(t => t.clips))
  pr('remove_from_timeline', { clipId: c.id, sequenceId: S, deleteMode: 'lift' });

const batch = (track, withAudio) => items.filter(i => i.track === track).map(i => ({
  projectItemId: ITEM[i.clip], trackIndex: track === 'V1' ? 0 : 1, time: T(i.at),
  linkAudio: withAudio && i.audio !== false, sourceInPoint: T(i.in), sourceOutPoint: T(i.out) }));
// V2 FIRST: with linkAudio:false the connector deletes the audio it thinks belongs to the new clip — it matched our
// A1 dialogue when a same-media cutaway started on the same frame. Laying V2 while A1 is empty avoids that.
for (const [track, withAudio] of [['V2', false], ['V1', true]]) {
  const clips = batch(track, withAudio);
  if (!clips.length) continue;
  const r = pr('add_to_timeline_batch', { sequenceId: S, clips });
  console.log(track, r.status, 'placed', r.placed, 'failed', r.failed);
  if (r.failed) console.log(JSON.stringify(r.results.filter(x => !x.success), null, 1));
}
fs.writeFileSync('transcript/sequence_id_v2.txt', S + '\n');

// ---- verify --------------------------------------------------------------------------
const after = pr('list_sequence_tracks', { sequenceId: S });
fs.writeFileSync('transcript/pr_tracks_v2.json', JSON.stringify(after, null, 1));
let bad = 0;
const check = (label, placed, plan) => {
  placed = placed.slice().sort((a, b) => a.startTime - b.startTime);
  plan = plan.slice().sort((a, b) => a.at - b.at);
  if (placed.length !== plan.length) { bad++; console.log(`${label}: ${placed.length} clips placed vs ${plan.length} planned`); }
  plan.forEach((p, k) => {
    const c = placed[k]; if (!c) return;
    const e = [];
    if (fr(c.startTime) !== p.at) e.push(`start ${fr(c.startTime)}≠${p.at}`);
    if (fr(c.endTime) - fr(c.startTime) !== p.out - p.in) e.push(`len ${fr(c.endTime) - fr(c.startTime)}≠${p.out - p.in}`);
    if (label.startsWith('V')) {
      const props = pr('get_clip_properties', { clipId: c.id }).properties;
      if (fr(props.inPoint) !== p.in) e.push(`src in ${fr(props.inPoint)}≠${p.in}`);
    }
    if (e.length) { bad++; console.log(`${label} "${p.note}": ${e.join(', ')}`); }
  });
};
check('V1', after.videoTracks[0].clips, items.filter(i => i.track === 'V1'));
check('V2', after.videoTracks[1].clips, items.filter(i => i.track === 'V2'));
check('A1', after.audioTracks[0].clips, items.filter(i => i.track === 'V1' && i.audio !== false));
const strays = [...after.videoTracks.slice(2), ...after.audioTracks.slice(1)].flatMap(t => t.clips);
if (strays.length) { bad++; console.log(`unexpected clips on other tracks: ${strays.length}`); }
const end = Math.max(...items.map(i => i.at + i.out - i.in));
console.log(bad ? `${bad} PROBLEM(S)` : `ALL MATCH — ${items.length} clips, ${end} frames (${(end * FPS_DEN / FPS_NUM).toFixed(2)} s)`);
pr('save_project', {});
process.exit(bad ? 1 : 0);
