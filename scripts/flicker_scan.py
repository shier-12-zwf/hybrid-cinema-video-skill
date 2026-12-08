#!/usr/bin/env python3
"""
Zero-flicker & zero-static-hold automated QA scanner for 4K Remotion renders.
Detects 1-2 frame A-B-A glyph/UI flicker spikes and static holds (>3.5s) in subtitle/UI zones.

Usage:
  python3 scripts/flicker_scan.py final_4k.mp4 --fps 30
"""

import argparse
import sys
import cv2
import numpy as np


def scan_video(path: str, sample_fps: int = 30):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {path}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    step = max(1, int(round(fps / sample_fps)))

    prev2 = None
    prev1 = None
    flicker_hits = []
    sec_prev = None
    static_streak = 0
    max_static_streak = 0
    sec_diffs = []

    idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if idx % step == 0:
            small = cv2.resize(frame, (480, 360))
            gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
            # Subtitle band: bottom 15%
            sub_band = gray[int(360 * 0.84) : int(360 * 0.97), int(480 * 0.10) : int(480 * 0.90)]

            if prev2 is not None and prev1 is not None:
                # A-B-A single-frame drop signature: prev2 ~= curr, but prev1 differs sharply
                d_ac = float(np.mean(np.abs(sub_band - prev2)))
                d_ab = float(np.mean(np.abs(prev1 - prev2)))
                d_bc = float(np.mean(np.abs(sub_band - prev1)))
                if d_ac < 1.2 and d_ab > 7.5 and d_bc > 7.5:
                    flicker_hits.append((idx - step, round((idx - step) / fps, 2), round(d_ab, 2)))

            prev2 = prev1
            prev1 = sub_band

            # 1fps static-hold check
            if idx % int(round(fps)) == 0:
                if sec_prev is not None:
                    sd = float(np.mean(np.abs(gray - sec_prev)))
                    sec_diffs.append(sd)
                    if sd < 0.8:
                        static_streak += 1
                        max_static_streak = max(max_static_streak, static_streak)
                    else:
                        static_streak = 0
                sec_prev = gray
        idx += 1

    cap.release()
    print(f"Scanned {total} frames ({total / fps:.2f}s @ {fps:.1f}fps)")
    print(f"Subtitle/UI A-B-A flicker hits: {len(flicker_hits)}")
    for hit in flicker_hits[:10]:
        print(f"  - frame={hit[0]} ({hit[1]}s), delta={hit[2]}")
    if sec_diffs:
        print(
            f"1fps motion diff: min={min(sec_diffs):.2f}, median={np.median(sec_diffs):.2f}, "
            f"mean={np.mean(sec_diffs):.2f}, max_static_streak={max_static_streak}s"
        )
    return len(flicker_hits), max_static_streak


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", help="Path to rendered MP4")
    ap.add_argument("--fps", type=int, default=30)
    args = ap.parse_args()
    hits, static_s = scan_video(args.video, args.fps)
    if hits > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
