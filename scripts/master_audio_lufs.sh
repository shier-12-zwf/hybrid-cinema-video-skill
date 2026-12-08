#!/usr/bin/env bash
# Broadcast-grade -14.0 LUFS / -1.0 dBTP two-pass mastering with midrange-cleared voice-priority BGM ducking.
# Usage: bash scripts/master_audio_lufs.sh <voice.wav> <bgm.wav> <output.m4a>
set -euo pipefail

if [ $# -lt 3 ]; then
  echo "Usage: $0 <voice.wav> <bgm.wav> <output.m4a>" >&2
  exit 1
fi

VOICE="$1"
BGM="$2"
OUT="$3"
TMP_MIX="$(mktemp -t hybrid_mix_XXXXXX).wav"
trap 'rm -f "$TMP_MIX"' EXIT

# 1) Carve 220-550Hz midrange out of BGM so natural un-pitched voice stays crystal-clear, then sidechain-duck BGM -7dB under voice.
ffmpeg -y -v warning -i "$VOICE" -i "$BGM" \
  -filter_complex "\
    [0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=70,asplit=2[v_main][v_sc];\
    [1:a]aformat=sample_rates=48000:channel_layouts=stereo,equalizer=f=360:t=q:w=1.1:g=-5,volume=-12dB[bgm_eq];\
    [bgm_eq][v_sc]sidechaincompress=threshold=0.025:ratio=6:attack=15:release=240:makeup=1[bgm_duck];\
    [v_main][bgm_duck]amix=inputs=2:duration=first:normalize=0[mix]" \
  -map "[mix]" -c:a pcm_s24le "$TMP_MIX"

# 2) Two-pass EBU R128 loudnorm to -14.0 LUFS / -1.0 dBTP / LRA 4.0 LU.
STATS=$(ffmpeg -i "$TMP_MIX" -af "loudnorm=I=-14:TP=-1.0:LRA=4:print_format=json" -f null - 2>&1 | sed -n '/^{/,/^}/p')
M_I=$(python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["input_i"])' <<< "$STATS")
M_TP=$(python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["input_tp"])' <<< "$STATS")
M_LRA=$(python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["input_lra"])' <<< "$STATS")
M_TH=$(python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["input_thresh"])' <<< "$STATS")
M_OFF=$(python3 -c 'import json,sys; print(json.loads(sys.stdin.read())["target_offset"])' <<< "$STATS")

ffmpeg -y -v warning -i "$TMP_MIX" \
  -af "loudnorm=I=-14:TP=-1.0:LRA=4:measured_I=${M_I}:measured_TP=${M_TP}:measured_LRA=${M_LRA}:measured_thresh=${M_TH}:offset=${M_OFF}:linear=true" \
  -c:a aac -b:a 192k -ar 48000 "$OUT"

echo "OK: Mastered audio (-14.0 LUFS / -1.0 dBTP) -> $OUT"
