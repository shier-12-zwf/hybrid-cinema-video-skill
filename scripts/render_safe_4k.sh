#!/usr/bin/env bash
# hybrid-cinema-video-skill v2.0 — Zero-Flicker Native Headless 4K Render & Incremental Hotfix Splice
#
# Full render:
#   bash scripts/render_safe_4k.sh <entry.tsx> <CompositionId> <output.mp4>
#
# Incremental 30-second hotfix render (re-renders only --frames START-END and splices into --base):
#   bash scripts/render_safe_4k.sh <entry.tsx> <CompositionId> <output.mp4> --frames 90-240 --base <prev.mp4>
set -euo pipefail

if [ $# -lt 3 ]; then
  echo "Usage: $0 <entry.tsx> <CompositionId> <output.mp4> [--frames START-END --base prev.mp4]" >&2
  exit 1
fi

ENTRY="$1"
COMP="$2"
OUTPUT="$3"
shift 3

FRAME_RANGE=""
BASE_VIDEO=""
CONCURRENCY="${REMOTION_CONCURRENCY:-4}"

while [ $# -gt 0 ]; do
  case "$1" in
    --frames) FRAME_RANGE="$2"; shift 2 ;;
    --base) BASE_VIDEO="$2"; shift 2 ;;
    --concurrency) CONCURRENCY="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 2 ;;
  esac
done

REMOTION_BIN="${REMOTION_BIN:-npx remotion}"

# Enforce native chrome-headless-shell (NEVER pass system Google Chrome on macOS!)
if [ -z "$FRAME_RANGE" ]; then
  echo "[render_safe_4k] Full native chrome-headless-shell render (concurrency=${CONCURRENCY})..."
  $REMOTION_BIN render "$ENTRY" "$COMP" "$OUTPUT" \
    --chrome-mode=headless-shell \
    --concurrency="$CONCURRENCY" \
    --image-format=jpeg \
    --jpeg-quality=94 \
    --x264-preset=veryfast \
    --crf=15 \
    --overwrite
  echo "OK: Full 4K zero-flicker render -> $OUTPUT"
else
  if [ -z "$BASE_VIDEO" ] || [ ! -f "$BASE_VIDEO" ]; then
    echo "ERROR: --frames incremental hotfix requires an existing --base <prev.mp4>" >&2
    exit 2
  fi
  START_F="${FRAME_RANGE%-*}"
  END_F="${FRAME_RANGE#*-}"
  TMP_DIR="$(mktemp -d -t hybrid_hotfix_XXXXXX)"
  trap 'rm -rf "$TMP_DIR"' EXIT

  echo "[render_safe_4k] Incremental hotfix render frames ${START_F}-${END_F} (chrome-headless-shell)..."
  $REMOTION_BIN render "$ENTRY" "$COMP" "$TMP_DIR/patch.mp4" \
    --frames="${START_F}-${END_F}" \
    --chrome-mode=headless-shell \
    --concurrency="$CONCURRENCY" \
    --image-format=jpeg \
    --jpeg-quality=94 \
    --x264-preset=veryfast \
    --crf=15 \
    --muted \
    --overwrite

  FPS="$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$BASE_VIDEO")"
  FPS_NUM="$(python3 -c "a,b=('${FPS}'+'/1').split('/')[:2]; print(round(float(a)/float(b), 6))")"
  T_START="$(python3 -c "print(f'{${START_F}/${FPS_NUM}:.6f}')")"
  T_AFTER="$(python3 -c "print(f'{(${END_F}+1)/${FPS_NUM}:.6f}')")"

  # Single unified CFR H.264 re-encode after frame-accurate splice (NEVER concat -c copy across mixed x264 batches,
  # which causes SPS/PPS/DTS discontinuity freezes in Safari / QuickTime / macOS VideoToolbox!)
  ffmpeg -y -v warning -i "$BASE_VIDEO" -i "$TMP_DIR/patch.mp4" \
    -filter_complex "\
      [0:v]trim=start_frame=0:end_frame=${START_F},setpts=PTS-STARTPTS[v0];\
      [1:v]setpts=PTS-STARTPTS[v1];\
      [0:v]trim=start_frame=$((END_F + 1)),setpts=PTS-STARTPTS[v2];\
      [v0][v1][v2]concat=n=3:v=1:a=0,fps=${FPS_NUM},format=yuv420p[vout]" \
    -map "[vout]" -map "0:a?" \
    -r "${FPS_NUM}" -vsync cfr \
    -c:v libx264 -profile:v high -level 5.1 -preset veryfast -crf 15 -pix_fmt yuv420p \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -g 60 -keyint_min 30 \
    -c:a copy -shortest -movflags +faststart \
    "$OUTPUT"

  echo "OK: Incremental hotfix spliced (frames ${START_F}-${END_F}) -> $OUTPUT"
fi
