#!/bin/bash
# Master render: full-res parts → two-pass loudnorm (−14.2 LUFS / TP −1.4) → joined essay.
# usage: bash projects/wandavision-essay/scripts/master.sh [WV01|WV02|both]   (from repo root)
set -euo pipefail
export PATH=/opt/homebrew/bin:$PATH
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"; KO="$ROOT/Knock On"; OUT="$KO/out"
which="${1:-both}"
norm() { # in out
  local j; j=$(ffmpeg -hide_banner -nostats -i "$1" -af loudnorm=I=-14.2:TP=-1.4:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
  local mi mt ml mth off
  mi=$(echo "$j" | python3 -c "import sys,json;d=json.load(sys.stdin);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])")
  read mi mt ml mth off <<<"$mi"
  ffmpeg -v error -y -i "$1" -c:v copy -af "loudnorm=I=-14.2:TP=-1.4:LRA=11:measured_I=$mi:measured_TP=$mt:measured_LRA=$ml:measured_thresh=$mth:offset=$off:linear=true,aresample=48000" \
    -c:a aac -b:a 320k -movflags +faststart "$2"
}
part() { # comp name
  ( cd "$KO" && npx remotion render src/index.ts "$1" "out/${2}_raw.mp4" --crf=14 --pixel-format=yuv420p --color-space=bt709 --concurrency=4 --log=error )
  norm "$OUT/${2}_raw.mp4" "$OUT/${2}.mp4"
  ffmpeg -hide_banner -nostats -i "$OUT/${2}.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tr -s ' ' | tr '\n' ' '; echo " ← $2"
}
[[ "$which" == WV01 || "$which" == both ]] && part WV01 stay_tuned_part1
[[ "$which" == WV02 || "$which" == both ]] && part WV02 stay_tuned_part2
if [[ -f "$OUT/stay_tuned_part1.mp4" && -f "$OUT/stay_tuned_part2.mp4" ]]; then
  printf "file '%s'\nfile '%s'\n" "$OUT/stay_tuned_part1.mp4" "$OUT/stay_tuned_part2.mp4" > "$OUT/concat.txt"
  ffmpeg -v error -y -f concat -safe 0 -i "$OUT/concat.txt" -c copy -movflags +faststart "$OUT/stay_tuned_full_essay.mp4"
  echo "full essay: $(ffprobe -v quiet -show_entries format=duration -of csv=p=0 "$OUT/stay_tuned_full_essay.mp4") s"
fi
