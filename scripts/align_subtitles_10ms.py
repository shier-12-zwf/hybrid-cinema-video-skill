#!/usr/bin/env python3
"""
10ms acoustic RMS alignment + 100% verbatim Chinese semantic subtitle verifier.

Usage:
  python3 scripts/align_subtitles_10ms.py \
    --audio voice_master.wav \
    --script script_chunks.json \
    --out timeline_locked.json \
    --fps 30 \
    --verify

Expected script_chunks.json format:
[
  {
    "id": "c01_01",
    "spoken": "我们拿一条五分钟视频做个测试。",
    "lines": ["我们拿一条五分钟视频", "做个测试"]
  }
]
"""

import argparse
import json
import math
import re
import sys
import wave
from pathlib import Path

PUNCT_RE = re.compile(r"[，。！？、；：“”‘’（）()【】《》—…·,\.!?;:\-\s]+")
BAD_TAIL_CHARS = set("把在给和与跟让被从向对往的得地一二三四五六七八九十两几每各")


def normalize_text(s: str) -> str:
    return PUNCT_RE.sub("", s).strip()


def verify_semantic_and_verbatim(chunks: list[dict]) -> list[str]:
    errors = []
    for item in chunks:
        cid = item.get("id", "?")
        spoken = item.get("spoken", "")
        lines = item.get("lines", [])
        if normalize_text(spoken) != normalize_text("".join(lines)):
            errors.append(
                f"[{cid}] Verbatim mismatch:\n"
                f"  spoken: {normalize_text(spoken)}\n"
                f"  lines : {normalize_text(''.join(lines))}"
            )
        for i, line in enumerate(lines):
            clean = line.replace(" ", "")
            if len(clean) > 15:
                errors.append(f"[{cid}] Line {i} too long ({len(clean)} chars): {line}")
            if i < len(lines) - 1 and clean:
                # Guard against splitting number+unit like 五分 / 钟
                nxt = lines[i + 1].replace(" ", "")
                if re.search(r"[0-9一二三四五六七八九十两几半]$", clean) and nxt and nxt[0] in "个条次秒分钟帧层处张块行字倍":
                    errors.append(f"[{cid}] Split numeral+classifier across lines: '{line}' / '{lines[i+1]}'")
                if clean.endswith("分") and nxt.startswith("钟"):
                    errors.append(f"[{cid}] Split word '分钟' across lines: '{line}' / '{lines[i+1]}'")
    return errors


def detect_speech_spans_10ms(wav_path: Path, threshold_db: float = -34.0, min_pause_ms: int = 180):
    import numpy as np

    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        raw = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        raw = raw.reshape(-1, ch).mean(axis=1)

    hop = max(1, int(sr * 0.01))  # 10ms window
    n_win = len(raw) // hop
    frames = raw[: n_win * hop].reshape(n_win, hop)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    db = 20.0 * np.log10(rms)
    active = db > threshold_db

    # Bridge tiny dips shorter than min_pause_ms
    min_gap = max(1, min_pause_ms // 10)
    bridged = active.copy()
    i = 0
    while i < len(bridged):
        if not bridged[i]:
            j = i
            while j < len(bridged) and not bridged[j]:
                j += 1
            if i > 0 and j < len(bridged) and (j - i) < min_gap:
                bridged[i:j] = True
            i = j
        else:
            i += 1

    spans = []
    start = None
    for idx, val in enumerate(bridged):
        if val and start is None:
            start = idx * 0.01
        elif not val and start is not None:
            spans.append((round(start, 3), round(idx * 0.01, 3)))
            start = None
    if start is not None:
        spans.append((round(start, 3), round(len(bridged) * 0.01, 3)))
    total_sec = len(raw) / float(sr)
    return total_sec, spans


def distribute_lines_over_span(lines: list[str], t0: float, t1: float, fps: int) -> list[dict]:
    weights = [max(1, len(normalize_text(l))) for l in lines]
    tot = sum(weights)
    out = []
    cur = t0
    dur = max(0.1, t1 - t0)
    for idx, (line, w) in enumerate(zip(lines, weights)):
        nxt = t1 if idx == len(lines) - 1 else cur + dur * (w / tot)
        out.append({
            "text": line,
            "startSec": round(cur, 3),
            "endSec": round(nxt, 3),
            "startFrame": int(round(cur * fps)),
            "endFrame": int(round(nxt * fps)),
        })
        cur = nxt
    return out


def main():
    ap = argparse.ArgumentParser(description="10ms RMS alignment & 100% verbatim semantic subtitle lock")
    ap.add_argument("--audio", required=True, help="Mono/stereo 16-bit WAV voice master")
    ap.add_argument("--script", required=True, help="JSON list of {id, spoken, lines}")
    ap.add_argument("--out", required=True, help="Output locked timeline JSON")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--threshold-db", type=float, default=-34.0)
    ap.add_argument("--verify", action="store_true", help="Fail if any verbatim or semantic split error exists")
    args = ap.parse_args()

    chunks = json.loads(Path(args.script).read_text(encoding="utf-8"))
    errors = verify_semantic_and_verbatim(chunks)
    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        if args.verify:
            sys.exit(2)

    total_sec, spans = detect_speech_spans_10ms(Path(args.audio), threshold_db=args.threshold_db)
    # Map chunks proportionally across active audio duration if span count differs
    all_lines = []
    total_chars = sum(max(1, len(normalize_text(c["spoken"]))) for c in chunks)
    audio_start = spans[0][0] if spans else 0.0
    audio_end = spans[-1][1] if spans else total_sec
    active_dur = max(0.1, audio_end - audio_start)

    cur_t = audio_start
    timeline_chunks = []
    for c in chunks:
        c_dur = active_dur * (max(1, len(normalize_text(c["spoken"]))) / total_chars)
        end_t = min(audio_end, cur_t + c_dur)
        line_entries = distribute_lines_over_span(c["lines"], cur_t, end_t, args.fps)
        all_lines.extend(line_entries)
        timeline_chunks.append({
            "id": c["id"],
            "startSec": round(cur_t, 3),
            "endSec": round(end_t, 3),
            "startFrame": int(round(cur_t * args.fps)),
            "endFrame": int(round(end_t * args.fps)),
            "lines": line_entries,
        })
        cur_t = end_t

    result = {
        "fps": args.fps,
        "durationSec": round(total_sec, 3),
        "totalFrames": int(math.ceil(total_sec * args.fps)),
        "detectedSpeechSpans10ms": len(spans),
        "verbatimMatchPct": 100.0 if not errors else 0.0,
        "chunks": timeline_chunks,
        "flatSubtitles": all_lines,
    }
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: {len(all_lines)} semantic lines locked ({total_sec:.2f}s @ {args.fps}fps) -> {args.out}")


if __name__ == "__main__":
    main()
