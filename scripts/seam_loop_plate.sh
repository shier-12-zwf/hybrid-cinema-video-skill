#!/usr/bin/env bash
# Turn a 4-5s cinema plate into a seamless ~8-10s ping-pong breathing loop (30fps CFR, zero hard-cut seam).
# Usage: bash scripts/seam_loop_plate.sh <input.mp4> <output_loop.mp4> [fps=30]
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "Usage: $0 <input.mp4> <output_loop.mp4> [fps=30]" >&2
  exit 1
fi

INPUT="$1"
OUTPUT="$2"
FPS="${3:-30}"

ffmpeg -y -v warning -i "$INPUT" \
  -filter_complex "[0:v]fps=${FPS},setpts=PTS-STARTPTS,split=2[fwd][rev_in];[rev_in]reverse,setpts=PTS-STARTPTS[rev];[fwd][rev]concat=n=2:v=1:a=0,format=yuv420p[v]" \
  -map "[v]" -an \
  -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p -movflags +faststart \
  "$OUTPUT"

echo "OK: Seamless breathing loop written to $OUTPUT"
