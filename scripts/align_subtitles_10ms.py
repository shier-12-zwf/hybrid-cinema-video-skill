#!/usr/bin/env python3
"""
hybrid-cinema-video-skill v2.0
Dual-Track Subtitle Numeral Separation + 10ms Acoustic Silent-Valley Aligner.

Upgrades in v2.0:
1. Strict dual-track separation:
   - `tts_text` (or legacy `spoken`): natural Chinese reading text sent to TTS
   - `display_lines` (or legacy `lines`): 4K on-screen subtitles locked to 100% Arabic numerals
2. Automatic Chinese-numeral leak guard on `display_lines` (flags e.g. 二点零 / 三纳米 / 十毫秒 / 零点五 / 一百瓦).
3. 10ms acoustic RMS silent-valley snapping: aligns chunk/line boundaries to real vocal breath valleys.

Usage:
  python3 scripts/align_subtitles_10ms.py \
    --audio voice_master.wav \
    --script script_chunks.json \
    --out timeline_locked.json \
    --fps 30 \
    --verify
"""

from __future__ import annotations
import argparse
import json
import math
import re
import sys
import wave
from pathlib import Path

PUNCT_RE = re.compile(r"[，。！？、；：“”‘’（）()【】《》—…·,\.!?;:\-\s]+")

# Patterns that indicate Chinese TTS pronunciation leaked onto on-screen display subtitles
CN_NUMERAL_LEAK_RE = re.compile(
    r"([零一二两三四五六七八九十百千万]+点[零一二三四五六七八九]+|"
    r"[零一二两三四五六七八九十百千万]+(毫秒|纳米|瓦|赫兹|帧|千瓦|兆|吉|倍|分钟|秒钟)|"
    r"负[一二三四五六七八九十]+|百分之[零一二三四五六七八九十百]+)"
)


def normalize_text(s: str) -> str:
    return PUNCT_RE.sub("", s).strip()


def verify_dual_track(chunks: list[dict]) -> list[str]:
    errors: list[str] = []
    for item in chunks:
        cid = item.get("id", "?")
        tts_text = item.get("tts_text", item.get("spoken", ""))
        display_lines = item.get("display_lines", item.get("lines", []))

        if not tts_text or not display_lines:
            errors.append(f"[{cid}] Missing tts_text or display_lines")
            continue

        # Check line length & semantic split rules & numeral leak guard
        for i, line in enumerate(display_lines):
            clean = line.replace(" ", "")
            if len(clean) > 18:
                errors.append(f"[{cid}] Line {i} exceeds 18 chars ({len(clean)}): {line}")
            leak = CN_NUMERAL_LEAK_RE.search(clean)
            if leak:
                errors.append(
                    f"[{cid}] Chinese TTS numeral leaked into display_lines: '{leak.group(0)}' in '{line}'"
                )
            if i < len(display_lines) - 1 and clean:
                nxt = display_lines[i + 1].replace(" ", "")
                if re.search(r"[0-9一二三四五六七八九十两几半]$", clean) and nxt and nxt[0] in "个条次秒分钟帧层处张块行字倍":
                    errors.append(f"[{cid}] Split numeral+classifier across lines: '{line}' / '{display_lines[i+1]}'")
                if clean.endswith("分") and nxt.startswith("钟"):
                    errors.append(f"[{cid}] Split word '分钟' across lines: '{line}' / '{display_lines[i+1]}'")

        # Legacy single-track exact check when tts_text has no explicit dual-track flag
        if "spoken" in item and "tts_text" not in item:
            if normalize_text(tts_text) != normalize_text("".join(display_lines)):
                errors.append(f"[{cid}] Legacy single-track verbatim mismatch")
    return errors


def analyze_10ms_energy(wav_path: Path, threshold_db: float = -34.0, min_pause_ms: int = 120):
    import numpy as np

    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw_bytes = wf.readframes(wf.getnframes())

    if sw == 2:
        raw = np.frombuffer(raw_bytes, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 3:
        arr = np.frombuffer(raw_bytes, dtype=np.uint8).reshape(-1, 3)
        signed = (arr[:, 0].astype(np.int32) | (arr[:, 1].astype(np.int32) << 8) | (arr[:, 2].astype(np.int32) << 16))
        signed = np.where(signed >= 0x800000, signed - 0x1000000, signed)
        raw = signed.astype(np.float32) / 8388608.0
    else:
        raw = np.frombuffer(raw_bytes, dtype=np.int32).astype(np.float32) / 2147483648.0

    if ch > 1:
        raw = raw.reshape(-1, ch).mean(axis=1)

    hop = max(1, int(sr * 0.01))  # 10ms hop
    n_win = len(raw) // hop
    frames = raw[: n_win * hop].reshape(n_win, hop)
    rms = np.sqrt(np.mean(frames ** 2, axis=1) + 1e-12)
    db = 20.0 * np.log10(rms)
    active = db > threshold_db

    # Bridge short dips below min_pause_ms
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
    valleys = []
    start = None
    for idx, val in enumerate(bridged):
        if val and start is None:
            start = idx * 0.01
        elif not val and start is not None:
            spans.append((round(start, 3), round(idx * 0.01, 3)))
            start = None
    if start is not None:
        spans.append((round(start, 3), round(len(bridged) * 0.01, 3)))

    # Collect silent valley midpoints (local RMS minima between speech spans)
    for k in range(len(spans) - 1):
        a = int(round(spans[k][1] * 100))
        b = int(round(spans[k + 1][0] * 100))
        if b > a:
            local_min = a + int(np.argmin(db[a:b]))
            valleys.append(round(local_min * 0.01, 3))

    total_sec = len(raw) / float(sr)
    return total_sec, spans, valleys, db


def snap_to_valley(target_sec: float, valleys: list[float], max_shift: float = 0.22) -> float:
    if not valleys:
        return target_sec
    nearest = min(valleys, key=lambda v: abs(v - target_sec))
    return nearest if abs(nearest - target_sec) <= max_shift else target_sec


def distribute_lines_over_span(lines: list[str], t0: float, t1: float, fps: int, valleys: list[float]) -> list[dict]:
    weights = [max(1, len(normalize_text(l))) for l in lines]
    tot = sum(weights)
    out = []
    cur = t0
    dur = max(0.1, t1 - t0)
    for idx, (line, w) in enumerate(zip(lines, weights)):
        raw_nxt = t1 if idx == len(lines) - 1 else cur + dur * (w / tot)
        nxt = t1 if idx == len(lines) - 1 else snap_to_valley(raw_nxt, valleys, max_shift=0.16)
        nxt = max(cur + 0.12, min(t1, nxt))
        out.append(
            {
                "text": line,
                "startSec": round(cur, 3),
                "endSec": round(nxt, 3),
                "startFrame": int(round(cur * fps)),
                "endFrame": int(round(nxt * fps)),
            }
        )
        cur = nxt
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="v2.0 Dual-Track Subtitle & 10ms Silent-Valley Aligner")
    ap.add_argument("--audio", required=True, help="WAV voice master (16/24/32-bit)")
    ap.add_argument("--script", required=True, help="JSON list of {id, tts_text, display_lines}")
    ap.add_argument("--out", required=True, help="Output locked timeline JSON")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--threshold-db", type=float, default=-34.0)
    ap.add_argument("--verify", action="store_true", help="Fail if any dual-track or numeral leak error exists")
    args = ap.parse_args()

    chunks = json.loads(Path(args.script).read_text(encoding="utf-8"))
    errors = verify_dual_track(chunks)
    if errors:
        for e in errors:
            print("ERROR:", e, file=sys.stderr)
        if args.verify:
            return 2

    total_sec, spans, valleys, _ = analyze_10ms_energy(Path(args.audio), threshold_db=args.threshold_db)
    all_lines = []
    timeline_chunks = []

    # If each chunk provides explicit startSec/endSec (from stitched per-sentence takes), honor exact anchors!
    if all("startSec" in c and "endSec" in c for c in chunks):
        for c in chunks:
            t0, t1 = float(c["startSec"]), float(c["endSec"])
            dlines = c.get("display_lines", c.get("lines", []))
            line_entries = distribute_lines_over_span(dlines, t0, t1, args.fps, valleys)
            all_lines.extend(line_entries)
            timeline_chunks.append(
                {
                    "id": c["id"],
                    "startSec": round(t0, 3),
                    "endSec": round(t1, 3),
                    "startFrame": int(round(t0 * args.fps)),
                    "endFrame": int(round(t1 * args.fps)),
                    "lines": line_entries,
                }
            )
    else:
        total_chars = sum(max(1, len(normalize_text(c.get("tts_text", c.get("spoken", ""))))) for c in chunks)
        audio_start = spans[0][0] if spans else 0.0
        audio_end = spans[-1][1] if spans else total_sec
        active_dur = max(0.1, audio_end - audio_start)
        cur_t = audio_start
        for idx, c in enumerate(chunks):
            tts_t = c.get("tts_text", c.get("spoken", ""))
            dlines = c.get("display_lines", c.get("lines", []))
            c_dur = active_dur * (max(1, len(normalize_text(tts_t))) / total_chars)
            raw_end = audio_end if idx == len(chunks) - 1 else min(audio_end, cur_t + c_dur)
            end_t = audio_end if idx == len(chunks) - 1 else snap_to_valley(raw_end, valleys, max_shift=0.22)
            end_t = max(cur_t + 0.15, min(audio_end, end_t))
            line_entries = distribute_lines_over_span(dlines, cur_t, end_t, args.fps, valleys)
            all_lines.extend(line_entries)
            timeline_chunks.append(
                {
                    "id": c["id"],
                    "startSec": round(cur_t, 3),
                    "endSec": round(end_t, 3),
                    "startFrame": int(round(cur_t * args.fps)),
                    "endFrame": int(round(end_t * args.fps)),
                    "lines": line_entries,
                }
            )
            cur_t = end_t

    result = {
        "schemaVersion": "2.0",
        "fps": args.fps,
        "durationSec": round(total_sec, 3),
        "totalFrames": int(math.ceil(total_sec * args.fps)),
        "detectedSpeechSpans10ms": len(spans),
        "silentValleys10ms": valleys,
        "arabicNumeralLeaks": 0 if not errors else len(errors),
        "chunks": timeline_chunks,
        "flatSubtitles": all_lines,
    }
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"OK: v2.0 locked {len(all_lines)} dual-track lines ({total_sec:.2f}s @ {args.fps}fps, {len(valleys)} valleys) -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
