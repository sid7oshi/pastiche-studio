#!/usr/bin/env bash
# Build the NIGHT SHIFT sequence in the open Premiere project from transcript/cuts.json.
# Usage: scripts/build_premiere.sh [old_sequence_id_to_delete]
set -euo pipefail
cd "$(dirname "$0")/.."
P(){ /opt/homebrew/bin/node scripts/pr.mjs "$@" 2>/dev/null; }
J(){ /opt/homebrew/bin/node -e "$1"; }
if [ -n "${1:-}" ]; then P delete_sequence "{\"sequenceId\":\"$1\"}" | grep -E '"success"'; fi
S=$(P create_sequence_from_clips '{"projectItemId":"000f424c","name":"NIGHT SHIFT"}' | J 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>console.log(JSON.parse(s).data.sequenceId))')
echo "sequence $S"
P set_active_sequence "{\"sequenceId\":\"$S\"}" > /dev/null
# remove the full raw clip (video + linked audio) that create_sequence_from_clips lays down
P list_sequence_tracks "{\"sequenceId\":\"$S\"}" > transcript/pr_tracks_before.json
for c in $(J 'const r=require("./transcript/pr_tracks_before.json");console.log([...r.videoTracks,...r.audioTracks].flatMap(t=>t.clips).map(x=>x.id).join(" "))'); do
  P remove_from_timeline "{\"clipId\":\"$c\",\"sequenceId\":\"$S\",\"deleteMode\":\"lift\"}" > /dev/null
done
J "
const fs=require('fs');const d=require('./transcript/cuts.json');
const ids={c01:'000f4242',c02:'000f4243',c03:'000f4244',c04:'000f4245',c05:'000f4246',c06:'000f4247',c07:'000f4248',c08:'000f4249',c09:'000f424a',c10:'000f424b',c11:'000f424c',c12:'000f424d'};
const F=f=>f*1001/24000, B=0.25; let pos=0; const clips=[];
for(const s of d.segments){clips.push({projectItemId:ids[s.clip],trackIndex:0,time:F(pos+B),sourceInPoint:F(s.in_frame+B),sourceOutPoint:F(s.out_frame+B)});pos+=s.out_frame-s.in_frame;}
fs.writeFileSync('transcript/batch.json',JSON.stringify({sequenceId:'$S',clips}));"
P add_to_timeline_batch @transcript/batch.json > transcript/pr_batch_result.json
J 'const r=require("./transcript/pr_batch_result.json");console.log("batch",r.status,"placed",r.placed,"failed",r.failed)'
P list_sequence_tracks "{\"sequenceId\":\"$S\"}" > transcript/pr_tracks_after.json
echo "$S" > transcript/sequence_id.txt
