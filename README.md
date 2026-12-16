<p align="center">
  <img src="docs/assets/hero-banner.png" alt="Hybrid Cinema Video Skill v2.0 Banner" width="100%" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Version-v2.0.1-D8B878?style=for-the-badge" alt="Version v2.0.1" />
  <img src="https://img.shields.io/badge/License-MIT-34D399?style=for-the-badge" alt="MIT License" />
  <img src="https://img.shields.io/badge/Output-4K%204%3A3%20%7C%2016%3A9-111111?style=for-the-badge" alt="4K Output" />
  <img src="https://img.shields.io/badge/Compatible-Codex%20%7C%20Claude%20Code%20%7C%20Cursor-222222?style=for-the-badge" alt="Agent Compatibility" />
</p>

# Hybrid Cinema Video Skill v2.0（AI 视频「混合路径」全自动开源工作流）

> **别在「纯生成视频（改字崩片）」和「纯写代码（塑料 PPT 感）」之间二选一了。**
> 从一个**彻底空白的文件夹**开始，1 分钟装进 **Codex / Claude Code / Cursor**，发 **2 句大白话**自动跑出 **4K 纯黑电影级科普成片**，临时改错字、调半秒运镜只需发 **1 句大白话**、实测 **22.96 秒精准局部热修**，并自带 4 项自动化出片体检门禁。

---

## 🎬 3 秒直看成片质感（空文件夹实机跑出）

下面这条 **《芯片 3nm 热密度》15 秒纯黑 4K 实机样片**，就是用本 Skill v2.0.1 从空白目录初始化、纯代码 Three.js / WebGL2 PBR 实时渲染（3nm GAA 硅晶圆微距 → 3D 红外热力拓扑曲面 → 360° 爆炸拆解紫铜微水道散热）并实测 22.96 秒局部热修后自动产出的真实成片：

<p align="center">
  <img src="docs/assets/demo-3nm-chip.gif" alt="15s Pure-Code 3D PBR + 4K Vector Sample Preview" width="76%" />
</p>

> 🔊 **带原声配乐高清版预览**：点击查看/下载 [`docs/assets/demo-3nm-chip-preview.mp4`](./docs/assets/demo-3nm-chip-preview.mp4)（1280×960 H.264 + 暗室科技电子立体声）。

---

## ✨ v2.0 升级了什么？（对比 v1.0）

| 能力模块 | v1.0 | v2.0 硬核升级 |
| :--- | :--- | :--- |
| **安装与目录初始化** | 手动 `git clone`、手工建文件夹 | `install_to_codex.sh` 一键装入 `~/.agents/skills/` + 4 项本机依赖自动体检 + `init_episode.py` 0.06 秒生成规范剧集目录 |
| **高光 3D 镜头能力** | 仅 2D Remotion 图文 + 生成底片 | 新增 `PureCode3DPBRStage.tsx` **纯代码 3D/WebGL2 PBR 暗室模板**（0 Blender / 0 外部贴图，三点影视光、线框扫光、参数一行可改） |
| **双轨字幕与对拍** | 单轨校验（易泄露「二点零」上屏） | `align_subtitles_10ms.py` v2.0.1 **彻底分离读音轨与显示轨**（屏幕锁死 100% 阿拉伯数字）+ **本机 `faster-whisper` 字级强制对齐（中位误差 `0ms`）** + 10ms 声学静音谷锁帧 |
| **渲染、热修与体检** | 仅提供单脚本 `flicker_scan.py` | `render_safe_4k.sh` 锁死原生 `chrome-headless-shell` + 统一 `High@5.1 CFR` 防解码卡死封装 + `--frames` 局部热修 + `qa_gate.py` 4 项全绿门禁 |

<p align="center">
  <img src="docs/assets/architecture-v2.png" alt="Hybrid Cinema Video Skill v2.0 Architecture" width="100%" />
</p>

---

## 🧩 四大核心模块详解

### 1️⃣ Codex 一键安装、依赖体检与空目录初始化
不再手动排坑、不再让封面/分镜/配音散落桌面：
- `scripts/install_to_codex.sh`：自动挂入 Codex 全局技能目录 `~/.agents/skills/hybrid-cinema-video-skill`，一键体检 **Node.js `>=18`、Remotion 原生 `chrome-headless-shell`、`ffmpeg` + Python (`numpy`/`opencv`)、本地配音环境变量**，缺哪项直接给出精确安装命令；
- `scripts/init_episode.py`：在任意空白文件夹 0.06 秒初始化规范剧集结构（顶层只留成品 MP4、三尺寸封面与发布文案，`工程与分镜稿/`、`refs/`、`历史版本/` 自动隔离）。

### 2️⃣ 纯代码 3D / WebGL2 PBR 暗室高光镜头（0 外部三维软件）
沉淀自实战的 `templates/PureCode3DPBRStage.tsx` 与 [`references/3d-webgl-pbr-shot-guide.md`](./references/3d-webgl-pbr-shot-guide.md)：面对芯片微距、精密金属机械、着色器扫光等高光奇观，直接由大模型写 Three.js / GLSL 纯代码在 `RGB(0,0,0)` 纯黑影棚打三点影视光实时渲染，角度、材质与推镜时刻全部参数化，改稿零返工。

<p align="center">
  <img src="docs/assets/feature-3d-pbr.png" alt="Pure-Code 3D PBR Dark Studio Gallery" width="100%" />
</p>

### 3️⃣ 双轨字幕数字分离 + 本机 Whisper 字级强制对齐 + 10ms 静音谷对拍
彻底解决中文科技科普「汉字数字泄露上屏」与「按字数比例硬切导致数字/英文句漂移 0.5–1.8 秒」两大痛点：
- **Track A (`tts_text`)**：专供语音引擎自然念读（如 `三纳米 / 一百瓦 / 二点零 / 十毫秒`），严守 `pitch_rate=0` 零变调自然原声；
- **Track B (`display_lines`)**：强制锁死 100% 标准阿拉伯数字（`3nm / 100W / 2.0 / 10ms`），自动正则拦截任何汉字读音数字泄露；
- **本机 CPU `faster-whisper` 字级强制对齐（`--asr-backend whisper`，0 API 费用）**：实测 93 句锚点命中率 `97.2%`、中位起止误差 `0.0ms`，彻底根治音画不同步，并输出 `--audit-out subtitle_sync_audit.json` 同步体检报告。

<p align="center">
  <img src="docs/assets/feature-subtitles-10ms.png" alt="Dual-Track Subtitles & 10ms Silent Valley Sync" width="100%" />
</p>

### 4️⃣ 22.96 秒精准局部热修 + 4 项自动化出片体检门禁
临时发现数据打错（如 `10W → 100W`）或某镜推镜慢了 `0.5秒`？无需推倒重剪：只改 2 行参数，调用 `scripts/render_safe_4k.sh --frames` 局部重渲染变动镜头并经统一 `H.264 High@5.1 CFR` 封装缝回主轨，再用 `scripts/qa_gate.py` 一次性跑完 **零闪字 / 纯黑零异常码 / `-14 LUFS` 与数字分离 / 发布文案合规** 四项全绿门禁！

<p align="center">
  <img src="docs/assets/demo-hotfix-compare.gif" alt="Live 10W to 100W Hotfix Laser Compare" width="76%" />
</p>

<p align="center">
  <img src="docs/assets/feature-hotfix-qa.png" alt="Hotfix Diff & 4/4 Automated QA Gate Dashboard" width="100%" />
</p>

---

## 🚀 3 步极简上手（1 分钟装进 Codex）

### Step 1 · 克隆并一键装入 Codex
```bash
git clone https://github.com/shier-12-zwf/hybrid-cinema-video-skill.git
cd hybrid-cinema-video-skill

# 一键挂载到 ~/.agents/skills/ 并自动体检 4 项依赖
bash scripts/install_to_codex.sh
```
> 装完重启一次 Codex / Claude Code 对话，系统即自动识别 `hybrid-cinema-video-skill`。

### Step 2 · 在空文件夹 3 秒初始化一期项目
```bash
python3 scripts/init_episode.py --root ./my-videos --ep 01 --title chip-3nm
```

### Step 3 · 发 2 句大白话直接开跑（无需粘贴 400 字长提示词！）
进入新生成的文件夹打开 Codex，直接像跟同事交代活一样说：

> *“用 `hybrid-cinema-video-skill` 2.0，帮我做一条 15 秒科普样片，讲清楚芯片为什么越做越烫，带 `3nm` 热密度数据和 3D 芯片镜头。先给我看脚本和分镜，别急着配音。”*

等 Gate 1 脚本过稿、跑出成片后，如需临时改稿，直接发 **1 句大白话局部热修**：

> *“把第 2 镜的 `10W` 改成 `100W`，再把第 3 镜的 3D 芯片推镜往前挪 `0.5秒`，只重渲改动这两镜并重跑 4 项体检。”*

---

## 🛠️ 内置工程脚本速查

```bash
# 1) 4 项本机依赖体检
bash scripts/install_to_codex.sh --check-only

# 2) 空目录初始化标准剧集骨架
python3 scripts/init_episode.py --root ./episodes --ep 16 --title chip-3nm

# 3) 4-5 秒生成/实拍底片转 8 秒无缝呼吸回环
bash scripts/seam_loop_plate.sh input_4s.mp4 output_8s_loop.mp4

# 4) 双轨字幕数字分离 + 10ms 声学静音谷锁帧校验
python3 scripts/align_subtitles_10ms.py \
  --audio voice_master.wav \
  --script script_chunks.json \
  --out timeline_locked.json \
  --fps 30 --verify

# 5) 两遍 -14.0 LUFS / -1.0 dBTP 广电级人声闪避母带
bash scripts/master_audio_lufs.sh voice.wav bgm.wav final_master.m4a

# 6) 原生 chrome-headless-shell 零闪字全片渲染 / 增量局部热修
bash scripts/render_safe_4k.sh src/index.tsx Main final_4k.mp4
bash scripts/render_safe_4k.sh src/index.tsx Main final_4k_patched.mp4 --frames 120-359 --base final_4k.mp4

# 7) 四项自动化出片体检门禁（0 闪字 / 纯黑零异常码 / -14 LUFS 与全阿拉伯数字 / 文案合规）
python3 scripts/qa_gate.py --video final_4k_patched.mp4 --subtitles timeline_locked.json
```

---

## ⚠️ 实战血泪避坑指南（已全部固化进 v2.0 脚本）

1. **macOS 渲染严禁调用桌面版 Google Chrome**：传 `--browser-executable Google Chrome` 会触发 Metal 多进程光栅化随机丢 1–2 帧字形造成字幕闪字；v2.0 已在 `render_safe_4k.sh` 中锁死原生 `--chrome-mode=headless-shell --concurrency=4` 配合单例 `delayRender` 字体预加载；
2. **严禁对不同批次 H.264 片段做 `ffmpeg concat -c copy` 裸拼**：局部热修片段与旧主片若存在 x264 SPS/PPS/DTS 参数差异，Safari / QuickTime / VideoToolbox 硬件解码器会在拼接点精准卡死停播；v2.0 `render_safe_4k.sh` 在缝合后统一走单通道 `libx264 High@5.1 bt709 CFR -movflags +faststart` 规范重编码，保证全平台丝滑拖动；
3. **克隆自然人声严禁变调（`pitch_rate=0`）**：绝不用 `asetrate` 提速变调；如需让 BGM 与人声层次分明，直接在 BGM 的 `200–650Hz` 中频做 `-16 dB` 挖空让位人声。

---

## 📁 仓库目录结构

```text
hybrid-cinema-video-skill/
├── SKILL.md                                   # Agent Skill v2.0 主入口协议
├── README.md                                  # 项目门面、演示动图与 3 步快速上手指南
├── LICENSE                                    # MIT 开源协议
├── docs/assets/                               # README 高清图解、实机样片 GIF 与预览 MP4
├── references/
│   ├── 4-layer-hybrid-architecture.md         # 四层混合架构详述
│   ├── 3d-webgl-pbr-shot-guide.md             # [v2.0] 四栏分流与纯代码 3D PBR 暗室布光规范
│   ├── 8-engineering-rules.md                 # 八条极简单色画廊工程约束
│   └── semantic-subtitle-and-pacing.md        # 中文语义断句与双轨数字规范
├── scripts/
│   ├── install_to_codex.sh                    # [v2.0] Codex 一键挂入 + 4 项依赖体检
│   ├── init_episode.py                        # [v2.0] 空目录 0.06 秒初始化规范骨架
│   ├── align_subtitles_10ms.py                # [v2.0] 双轨数字分离 + 10ms 静音谷锁帧
│   ├── render_safe_4k.sh                      # [v2.0] 原生无头零闪字渲染 + 统一 CFR 局部热修
│   ├── qa_gate.py                             # [v2.0] 4 项自动化出片体检门禁
│   ├── seam_loop_plate.sh                     # 4-5s 底片转 8s 无缝呼吸回环
│   ├── master_audio_lufs.sh                   # -14 LUFS 广电母带 + 人声闪避
│   └── flicker_scan.py                        # A-B-A 闪字与静态帧核心扫描器
└── templates/
    ├── MonochromeGalleryStage.tsx             # [v2.0] 纯黑 RGB(0,0,0) 单色画廊样板
    └── PureCode3DPBRStage.tsx                 # [v2.0] 纯代码 3D/WebGL2 PBR 暗室参数化样板
```

---

## 环境依赖

- Node.js `>= 18` + Remotion `>= 4.0`（推荐原生 `chrome-headless-shell`）
- `ffmpeg` / `ffprobe`
- Python `>= 3.10` + `numpy` + `opencv-python`

## License

[MIT](./LICENSE) — 免费商用、自由修改与二次分发。欢迎 Star ⭐、提 Issue 或 PR 一起打磨更优雅的 AI 混合视频工作流！
