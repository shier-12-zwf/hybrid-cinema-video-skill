# Hybrid Cinema Video Skill v2.0（AI 视频「混合路径」全流程开源 Skill）

> **从空白文件夹装进 Codex，2 句大白话跑出 4K 电影级科普成片，1 句大白话 30 秒精准局部热修。**
> 这是一套可直接装进 **Codex / Claude Code / Cursor / Antigravity** 的 MIT 开源 Agent Skill，沉淀自「文峰Lab」EP11–EP16 实战跑通的混合路径全流程。

---

## v2.0 四项硬核升级（对比 v1.0）

| 模块 | v1.0 | v2.0 升级 |
| :--- | :--- | :--- |
| **安装与目录** | 手动 `git clone`、手工建文件夹 | `scripts/install_to_codex.sh` 一键装入 + 4 项依赖体检 + `scripts/init_episode.py` 3 秒初始化规范剧集骨架 |
| **高光 3D 镜头** | 仅 2D Remotion 图文 + AI 生成底片 | 新增 `templates/PureCode3DPBRStage.tsx` 纯代码 3D/WebGL2 PBR 暗室模板（0 外部素材，参数一行可改） |
| **双轨字幕对拍** | 单轨逐字校验（易泄露「二点零」上屏） | `scripts/align_subtitles_10ms.py` v2.0 强制分离 `tts_text` 与 100% 阿拉伯数字 `display_lines` + 10ms 静音谷锁帧 |
| **渲染与体检** | 仅单独提供 `flicker_scan.py` | `scripts/render_safe_4k.sh` 锁死原生 `chrome-headless-shell` 支持 `--frames` 30 秒热修 + `scripts/qa_gate.py` 4 项全绿门禁 |

---

## 1 分钟快速上手（Codex Quick Start）

```bash
# 1) 一键装入 Codex 全局技能目录并做 4 项环境体检
bash scripts/install_to_codex.sh

# 2) 在空白目录 3 秒初始化一期规范剧集骨架
python3 scripts/init_episode.py --root ./episodes --ep 16 --title chip-3nm

# 3) 双轨字幕数字分离 + 10ms 声学静音谷对拍
python3 scripts/align_subtitles_10ms.py \
  --audio voice_master.wav \
  --script script_chunks.json \
  --out timeline_locked.json \
  --fps 30 --verify

# 4) 原生无头零闪字 4K 渲染（或 --frames 30 秒局部增量热修）
bash scripts/render_safe_4k.sh src/index.tsx Main final_4k.mp4
bash scripts/render_safe_4k.sh src/index.tsx Main final_4k_patched.mp4 --frames 120-210 --base final_4k.mp4

# 5) 4 项自动化体检门禁（零闪字 / 纯黑零异常码 / -14 LUFS 与全阿拉伯数字 / 文案合规）
python3 scripts/qa_gate.py --video final_4k_patched.mp4 --subtitles timeline_locked.json
```

---

## 环境依赖

- Node.js `>= 18` + Remotion `>= 4.0`（强制原生 `chrome-headless-shell`，macOS 严禁系统桌面 Chrome 渲染）
- `ffmpeg` / `ffprobe`
- Python `>= 3.10` + `numpy` + `opencv-python`

## License

[MIT](./LICENSE) — 免费商用、自由修改与二次分发。
