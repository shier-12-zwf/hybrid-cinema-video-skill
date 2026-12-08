# Hybrid Cinema Video Skill（AI 视频「混合路径」全流程开源 Skill）

> **别在「直接生成视频」和「写代码做视频」之间二选一了。**
> 这是一套可直接装进 **Claude Code / Codex / Cursor / Antigravity** 的开源 Agent Skill，沉淀自「文峰Lab」实战跑通的 **4K 电影质感 × 代码精准可控** 混合视频制作全流程。

```text
┌─────────────────────────────────────────────────────────────────────────┐
│                    THE 4-LAYER HYBRID VIDEO PIPELINE                    │
├──────────────────┬──────────────────┬──────────────────┬────────────────┤
│ L1 物理底片层     │ L2 清晰信息层     │ L3 光学融合层     │ L4 精准秒表总线 │
│ Cinema Plates    │ 4K Vector Code   │ Optical Blend    │ 10ms Timecode  │
├──────────────────┼──────────────────┼──────────────────┼────────────────┤
│ • AI生成/实拍空镜 │ • Remotion 4K UI │ • 冷暖色温对齐    │ • 先声后画录干音│
│ • 严禁文字与按钮  │ • 图表/代码/排版  │ • 透明通道/叠底   │ • 10ms声波锁帧  │
│ • 8s 无缝呼吸回环 │ • 改字只动一行    │ • 细颗粒统一暗角  │ • -14 LUFS 母带 │
└──────────────────┴──────────────────┴──────────────────┴────────────────┘
```

---

## 为什么做这套 Skill？

单跑任何一条 AI 视频路线，做到深水区都会撞墙：

| 路线 | 强项 | 致命短板 |
| :--- | :--- | :--- |
| **纯生成模型（Diffusion）** | 真实火光、体积光、云海、写实景深 | 汉字笔画易糊；改一个数字或半秒停顿要**整段重抽**，光影构图跟着跑偏 |
| **纯代码渲染（Remotion / WebGL）** | 4K 矢量放大不糊；改字只动一行、零返工 | 写上千行代码做火焰/光影仍显塑料感；不给工程约束极易吐出僵硬 PPT |
| **混合路径（本 Skill）** | **L1 管电影光影 + L2 管 4K 精准信息 + L3 融光影 + L4 10ms 锁帧** | 一次性搭好组件与脚本后，长期系列创作改稿接近 **零返工** |

---

## 快速安装与使用（Quick Start）

### 方式一：安装为 Agent Skill（推荐）

```bash
# 克隆到全局 Agent Skills 目录（适配 Antigravity / Claude Code / Codex / OpenClaw）
git clone https://github.com/shier-12-zwf/hybrid-cinema-video-skill.git ~/.agents/skills/hybrid-cinema-video-skill
```

或直接放进任意项目的 `.agents/skills/hybrid-cinema-video-skill/` 目录，在对话中直接提示：
> *“使用 `hybrid-cinema-video-skill`，按四层混合路径和八条极简画廊工程标准，先帮我出这期主题的 Gate 1 人话逐字稿与分镜表。”*

### 方式二：单独调用内置工程脚本

```bash
# 1) 将 4-5 秒生成/实拍底片转为 8 秒无缝呼吸回环（消除硬重复 4s 跳帧穿帮）
bash scripts/seam_loop_plate.sh input_4s.mp4 output_8s_loop.mp4

# 2) 按 10ms 声波精度对齐人声干音与语义字幕，并执行 100.0% 逐字一致率校验
python3 scripts/align_subtitles_10ms.py \
  --audio voice_master.wav \
  --script script_chunks.json \
  --out timeline_locked.json \
  --verify

# 3) 两遍广电级 -14.0 LUFS / -1.0 dBTP 响度母带（含人声优先闪避）
bash scripts/master_audio_lufs.sh voice.wav bgm.wav final_master.m4a

# 4) 4K 终片零闪烁与静态帧体检
python3 scripts/flicker_scan.py final_4k.mp4 --fps 30
```

---

## 仓库目录结构

```text
hybrid-cinema-video-skill/
├── SKILL.md                                  # Agent Skill 主入口（四门禁全流程协议）
├── README.md                                 # 项目总览与快速上手指南
├── LICENSE                                   # MIT 开源协议
├── references/
│   ├── 4-layer-hybrid-architecture.md        # 四层混合架构 + 三栏镜头选型决策表
│   ├── 8-engineering-rules.md                # 八条极简画廊工程约束（一键喂给 AI）
│   └── semantic-subtitle-and-pacing.md       # 中文语义断句法 + 弹性语速 + 抽空节奏
├── scripts/
│   ├── align_subtitles_10ms.py               # 10ms 声波对齐 + 100% 逐字语义校验
│   ├── seam_loop_plate.sh                    # 4-5s 底片转 8s 无缝呼吸回环（ffmpeg）
│   ├── master_audio_lufs.sh                  # -14 LUFS 广电母带 + 人声闪避（ffmpeg）
│   └── flicker_scan.py                       # 零闪烁与静态帧自动化体检（OpenCV）
└── templates/
    └── MonochromeGalleryStage.tsx            # Remotion 4K 4:3 极简单色画廊组件样板
```

---

## 内置八条核心工程约束（节选）

1. **四层各干各拿手的事**：底片无字、信息矢量、光学融合、秒表对拍；
2. **运镜不撞招 · 快拍节奏**：开场 30 秒 ≥12 拍，常规单拍 ≤3.5 秒，多窗对照每 2 秒同步换景；
3. **先全景建立，再局部聚焦**：拒绝一上来就盲目裁切丢掉空间上下文；
4. **讲到重点，周围轻轻调暗**：用明暗层次自然带视线，不贴杂乱 45° 外挂箭头框；
5. **冷暖对齐 · 细颗粒融边**：消灭生硬贴纸感，让文字长进光影里；
6. **纯黑暗房 × 暖纸双舞台**：85% 纯黑极简画廊台（`#030304` + 瓷白 + 哑光香槟金 `#B89B72`）× 15% 暖亚麻物理对照台（`#DBD2C5`），全片清零彩虹描边与多余窗口红绿灯；
7. **先录音再配画 · 舒服音量**：自然无变调原声、中文语义断句 100% 逐字锁帧、`-14 LUFS` 统一响度 + 金句前 `0.4s` BGM 抽空；
8. **原生 4K 零闪烁体检**：Remotion 原生 `chrome-headless-shell` 渲染，强制通过防闪烁与静态帧体检。

---

## 环境依赖

- Node.js `>= 18` + Remotion `>= 4.0`（推荐原生 `chrome-headless-shell`）
- `ffmpeg` / `ffprobe`
- Python `>= 3.10`（可选 `numpy`、`opencv-python` 用于 `align_subtitles_10ms.py` 与 `flicker_scan.py`）

---

## License

[MIT](./LICENSE) — 免费商用、自由修改与二次分发。欢迎提 Issue / PR 一起把 AI 混合视频工作流打磨得更优雅！
