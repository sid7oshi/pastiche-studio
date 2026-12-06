#!/usr/bin/env bash
# Fine contact sheet: scripts/fine_sheet.sh <clip id> <start s> <end s> <step s> [label]
# 8x6 tiles, 240 px wide, timestamped with source time. Output: transcript/fine/<id>_<start>-<end>.jpg
set -euo pipefail
cd "$(dirname "$0")/.."
id=$1; a=$2; b=$3; step=$4
f=$(awk -F'\t' -v id="$id" '$1==id{print $2}' transcript/sheets/index.tsv)
out="transcript/fine/${id}_${a}-${b}.jpg"
ffmpeg -v error -y -ss "$a" -to "$b" -i "$f" -vf "fps=1/$step,scale=240:126,drawtext=text='$id %{eif\:t+$a\:d}s':x=3:y=3:fontsize=13:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=8x6:padding=2" -frames:v 1 "$out"
echo "$out"
