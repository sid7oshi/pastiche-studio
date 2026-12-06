// Compare the Premiere timeline (transcript/pr_tracks_after.json) with transcript/cuts.json, frame for frame.
import fs from 'node:fs';
const plan = JSON.parse(fs.readFileSync('transcript/cuts.json', 'utf8')).segments;
const tl = JSON.parse(fs.readFileSync('transcript/pr_tracks_after.json', 'utf8'));
const fps = 24000 / 1001, fr = s => Math.round(s * fps);
let bad = 0;
for (const [kind, tracks] of [['V', tl.videoTracks], ['A', tl.audioTracks]]) {
  const used = tracks.filter(t => t.clips.length);
  console.log(`${kind}: tracks with clips: ${used.map(t => t.index + 1).join(',') || 'none'}`);
  const clips = (tracks[0]?.clips || []).slice().sort((a, b) => a.startTime - b.startTime);
  if (clips.length !== plan.length) { console.log(`  COUNT MISMATCH: ${clips.length} on ${kind}1 vs ${plan.length} planned`); bad++; }
  let pos = 0;
  plan.forEach((s, i) => {
    const c = clips[i], want = s.out_frame - s.in_frame;
    if (!c) return;
    const st = fr(c.startTime), en = fr(c.endTime);
    const inF = c.inPoint !== undefined ? fr(c.inPoint) : null;
    const errs = [];
    if (st !== pos) errs.push(`start ${st}≠${pos}`);
    if (en - st !== want) errs.push(`len ${en - st}≠${want}`);
    if (inF !== null && inF !== s.in_frame) errs.push(`in ${inF}≠${s.in_frame}`);
    if (errs.length) { bad++; console.log(`  #${i + 1} ${s.note}: ${errs.join(', ')}`); }
    pos += want;
  });
  const last = clips[clips.length - 1];
  console.log(`  ${kind}1 total: ${last ? fr(last.endTime) : 0} frames (planned ${pos})`);
}
console.log(bad ? `${bad} problem(s)` : 'ALL MATCH');
