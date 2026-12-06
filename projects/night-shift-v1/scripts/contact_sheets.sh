#!/usr/bin/env bash
# Contact sheets: one frame every $STEP seconds, timestamped, 6x5 tiles per sheet.
set -euo pipefail
STEP=${STEP:-4}
OUT="transcript/sheets"
: > "$OUT/index.tsv"
i=0
for f in raw/*.mp4; do
  i=$((i+1)); id=$(printf "c%02d" $i)
  printf "%s\t%s\n" "$id" "$f" >> "$OUT/index.tsv"
  ffmpeg -v error -y -i "$f" -vf "fps=1/$STEP,scale=320:-2,drawtext=text='$id %{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x5:padding=4:color=black" -fps_mode vfr "$OUT/${id}_%02d.jpg"
done
