#!/usr/bin/env node
// Build a multi-track edit in the open Premiere project from an EDL, then verify it frame-exact and save.
//
// EDL (projects/<p>/edl.json):
// { "name": "SEQ", "fps": "24000/1001",
//   "sources": { "c01": "<projectItemId>", ... },                  // from list_project_items
//   "items": [ { "track": "V1", "clip": "c01", "in": 120, "out": 240, "at": 0, "audio": true, "note": "..." } ] }
// Frames are integers; `out` is exclusive; `at` is the timeline frame.
// Upper tracks (V2, V3, ...) are laid FIRST and silent; V1 is laid last with its audio on A1. Reason: with
// linkAudio:false the connector can delete an A-track clip of the same media starting on the same frame.
// Every time is passed as (frame + 0.25) / fps so Premiere lands on the intended frame whether it rounds or truncates.
//
// Usage: /opt/homebrew/bin/node scripts/pr_build.mjs <edl.json> [--replace <old sequence id>] [--dry-run]
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const edlPath = argv.find(a => !a.startsWith('--') && argv[argv.indexOf(a) - 1] !== '--replace');
if (!edlPath) { console.error('usage: pr_build.mjs <edl.json> [--replace <seqId>] [--dry-run]'); process.exit(2); }
const edl = JSON.parse(fs.readFileSync(edlPath, 'utf8'));
const [NUM, DEN] = String(edl.fps || '24000/1001').split('/').map(Number).concat([1]).slice(0, 2);
const T = f => (f + 0.25) * DEN / NUM;
const fr = s => Math.round(s * NUM / DEN);
const trackNo = t => { const m = /^V(\d+)$/.exec(t); if (!m) throw new Error(`bad track ${t}`); return Number(m[1]); };

// ---- validate the plan -----------------------------------------------------------------
export function validate(e) {
  const errs = [];
  for (const i of e.items) {
    if (!(i.clip in e.sources)) errs.push(`"${i.note}": unknown clip ${i.clip}`);
    if (!(Number.isInteger(i.in) && Number.isInteger(i.out) && Number.isInteger(i.at))) errs.push(`"${i.note}": in/out/at must be integer frames`);
    if (i.out <= i.in) errs.push(`"${i.note}": out <= in`);
    trackNo(i.track);
  }
  const tracks = [...new Set(e.items.map(i => i.track))];
  for (const t of tracks) {
    const xs = e.items.filter(i => i.track === t).sort((a, b) => a.at - b.at);
    for (let k = 1; k < xs.length; k++)
      if (xs[k].at < xs[k - 1].at + (xs[k - 1].out - xs[k - 1].in)) errs.push(`${t} overlap: "${xs[k - 1].note}" / "${xs[k].note}"`);
  }
  return errs;
}
const problems = validate(edl);
if (problems.length) { console.error(problems.join('\n')); process.exit(1); }
const tracks = [...new Set(edl.items.map(i => i.track))].sort((a, b) => trackNo(b) - trackNo(a)); // V3, V2, ..., V1
const end = Math.max(...edl.items.map(i => i.at + i.out - i.in));
console.log(`plan OK: ${edl.items.length} items on ${tracks.join(',')}, ${end} frames (${(end * DEN / NUM).toFixed(2)} s)`);
if (argv.includes('--dry-run')) process.exit(0);

function pr(tool, args) {
  const out = execFileSync('/opt/homebrew/bin/node', [path.join(here, 'pr.mjs'), tool, JSON.stringify(args)],
    { stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 << 20 }).toString();
  return JSON.parse(out);
}

// ---- build -----------------------------------------------------------------------------
const rep = argv.indexOf('--replace');
if (rep >= 0) console.log('delete old:', pr('delete_sequence', { sequenceId: argv[rep + 1] }).success);
const first = edl.items[0];
const created = pr('create_sequence_from_clips', { projectItemId: edl.sources[first.clip], name: edl.name });
const S = created.data?.sequenceId || created.sequenceId;
if (!S) { console.error('could not create sequence', JSON.stringify(created)); process.exit(1); }
console.log('sequence', edl.name, S);
pr('set_active_sequence', { sequenceId: S });
const before = pr('list_sequence_tracks', { sequenceId: S });
for (const c of [...before.videoTracks, ...before.audioTracks].flatMap(t => t.clips))
  pr('remove_from_timeline', { clipId: c.id, sequenceId: S, deleteMode: 'lift' });

for (const t of tracks) {
  const withAudio = t === 'V1';
  const clips = edl.items.filter(i => i.track === t).map(i => ({
    projectItemId: edl.sources[i.clip], trackIndex: trackNo(t) - 1, time: T(i.at),
    linkAudio: withAudio && i.audio !== false, sourceInPoint: T(i.in), sourceOutPoint: T(i.out) }));
  const r = pr('add_to_timeline_batch', { sequenceId: S, clips });
  console.log(t, r.status, 'placed', r.placed, 'failed', r.failed);
  if (r.failed) console.log(JSON.stringify(r.results.filter(x => !x.success), null, 1));
}
fs.writeFileSync(path.join(path.dirname(edlPath), 'sequence_id.txt'), S + '\n');

// ---- verify ----------------------------------------------------------------------------
const after = pr('list_sequence_tracks', { sequenceId: S });
let bad = 0;
const check = (label, placed, plan, checkSrc) => {
  placed = placed.slice().sort((a, b) => a.startTime - b.startTime);
  plan = plan.slice().sort((a, b) => a.at - b.at);
  if (placed.length !== plan.length) { bad++; console.log(`${label}: ${placed.length} placed vs ${plan.length} planned`); }
  plan.forEach((p, k) => {
    const c = placed[k]; if (!c) return;
    const e = [];
    if (fr(c.startTime) !== p.at) e.push(`start ${fr(c.startTime)}≠${p.at}`);
    if (fr(c.endTime) - fr(c.startTime) !== p.out - p.in) e.push(`len ${fr(c.endTime) - fr(c.startTime)}≠${p.out - p.in}`);
    if (checkSrc) {
      const props = pr('get_clip_properties', { clipId: c.id }).properties;
      if (props && fr(props.inPoint) !== p.in) e.push(`src in ${fr(props.inPoint)}≠${p.in}`);
    }
    if (e.length) { bad++; console.log(`${label} "${p.note}": ${e.join(', ')}`); }
  });
};
for (const t of tracks) check(t, after.videoTracks[trackNo(t) - 1]?.clips || [], edl.items.filter(i => i.track === t), true);
check('A1', after.audioTracks[0]?.clips || [], edl.items.filter(i => i.track === 'V1' && i.audio !== false), false);
console.log(bad ? `${bad} PROBLEM(S)` : `ALL MATCH: ${edl.items.length} clips, ${end} frames`);
pr('save_project', {});
process.exit(bad ? 1 : 0);
