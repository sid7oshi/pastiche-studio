#!/bin/bash
# contact sheet: sheet.sh <tag> <every_s> [start] [cols x rows]; cell i (row-major) = start + i*every
t=$1; ev=$2; ss=${3:-0}; tile=${4:-6x5}
ffmpeg -v error -y -ss $ss -i media/wandavision/src/$t.mp4 -vf "fps=1/$ev,scale=200:-2,pad=iw+4:ih+4:2:2:black,tile=$tile" -frames:v 1 media/wandavision/sheets/$t.jpg
