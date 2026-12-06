// For every V1 clip, read its source in/out from Premiere and compare with cuts.json (frames at 24000/1001).
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
const plan = JSON.parse(fs.readFileSync('transcript/cuts.json', 'utf8')).segments;
const clips = JSON.parse(fs.readFileSync('transcript/pr_tracks_after.json', 'utf8')).videoTracks[0].clips.sort((a, b) => a.startTime - b.startTime);
const files = Object.fromEntries(fs.readFileSync('transcript/sheets/index.tsv', 'utf8').trim().split('\n').map(l => l.split('\t')).map(([k, v]) => [k, v.split('/').pop().replace(/\s+/g, ' ')]));
const fr = s => Math.round(s * 24000 / 1001);
let bad = 0;
clips.forEach((c, i) => {
  const out = execFileSync('/opt/homebrew/bin/node', ['scripts/pr.mjs', 'get_clip_properties', JSON.stringify({ clipId: c.id })], { stdio: ['ignore', 'pipe', 'ignore'] }).toString();
  const p = JSON.parse(out).properties, s = plan[i];
  const errs = [];
  if (fr(p.inPoint) !== s.in_frame) errs.push(`in ${fr(p.inPoint)}≠${s.in_frame}`);
  if (fr(p.outPoint) !== s.out_frame) errs.push(`out ${fr(p.outPoint)}≠${s.out_frame}`);
  if (p.name.replace(/\s+/g, ' ') !== files[s.clip]) errs.push(`media ${p.name}≠${files[s.clip]}`);
  if (errs.length) { bad++; console.log(`#${i + 1} ${s.note}: ${errs.join(', ')}`); }
});
console.log(bad ? `${bad} source mismatch(es)` : `all ${clips.length} source in/out points and media match`);
