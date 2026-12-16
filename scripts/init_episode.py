#!/usr/bin/env python3
"""
hybrid-cinema-video-skill v2.0 — One-Command Episode Directory Initializer
Turns an empty directory into a clean, standardized episode workspace in <1 second.

Usage:
  python3 scripts/init_episode.py --root ./my-episodes --ep 16 --title chip-3nm
"""

from __future__ import annotations
import argparse
import datetime as dt
import json
import re
from pathlib import Path


def sanitize_slug(text: str) -> str:
    cleaned = re.sub(r"[\\/:*?\"<>|]+", "_", text.strip())
    return re.sub(r"\s+", "_", cleaned) or "untitled"


def main() -> int:
    ap = argparse.ArgumentParser(description="Initialize a standardized episode workspace.")
    ap.add_argument("--root", default=".", help="Parent directory where the episode folder is created")
    ap.add_argument("--ep", required=True, help="Episode number, e.g. 16")
    ap.add_argument("--title", required=True, help="Short episode title or slug")
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="ISO date prefix (default: today)")
    ap.add_argument("--aspect", default="4:3", choices=["4:3", "16:9", "9:16"], help="Target aspect ratio")
    args = ap.parse_args()

    ep_num = str(args.ep).zfill(2)
    slug = sanitize_slug(args.title)
    ep_dir = Path(args.root).resolve() / f"{args.date}_EP{ep_num}_{slug}"

    work_dir = ep_dir / "工程与分镜稿"
    refs_dir = ep_dir / "refs"
    hist_dir = ep_dir / "历史版本"
    for d in (work_dir, refs_dir, hist_dir, work_dir / "audio", work_dir / "qa", work_dir / "previews"):
        d.mkdir(parents=True, exist_ok=True)

    res_map = {"4:3": [2880, 2160], "16:9": [3840, 2160], "9:16": [2160, 3840]}
    width, height = res_map[args.aspect]

    config = {
        "episode": f"EP{ep_num}",
        "title": args.title,
        "date": args.date,
        "skillVersion": "2.0.0",
        "videoSpec": {
            "width": width,
            "height": height,
            "aspect": args.aspect,
            "fps": 30,
            "stageBackground": "#000000",
            "chromeMode": "headless-shell",
            "concurrency": 4,
            "audioTargetLUFS": -14.0,
            "audioMaxTruePeakDBTP": -1.0,
        },
        "gates": {
            "gate1_script_approved": False,
            "gate2_voice_and_sample_approved": False,
            "gate3_full_render_qa_passed": False,
        },
    }

    (work_dir / "ep_config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

    templates = {
        work_dir / "OUTLINE.md": f"# EP{ep_num} 大纲 · {args.title}\n\n- 体裁定位：单一纯粹结构（严禁拼盘）\n- 核心目标：\n- 唯一目录树：\n",
        work_dir / "SCRIPT.md": f"# EP{ep_num} 逐字口播稿 · {args.title}\n\n> 双轨规范：屏幕字幕 100% 阿拉伯数字；TTS 读音映射独立存放，绝不上屏。\n\n## S01 开篇\n\n",
        work_dir / "SHOTLIST.md": f"# EP{ep_num} 分镜表 · {args.title}\n\n| 镜号 | 轨道(2D/3D PBR/实录) | 画面内容 | 运镜配方 |\n| :--- | :--- | :--- | :--- |\n",
    }
    for path, content in templates.items():
        if not path.exists():
            path.write_text(content, encoding="utf-8")

    print(f"OK: Initialized EP{ep_num} workspace -> {ep_dir}")
    print("  ├── 工程与分镜稿/ (ep_config.json, OUTLINE.md, SCRIPT.md, SHOTLIST.md, audio/, qa/, previews/)")
    print("  ├── refs/")
    print("  └── 历史版本/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
