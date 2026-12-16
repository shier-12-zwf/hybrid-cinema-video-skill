---
name: hybrid-cinema-video-skill
description: Production-grade Agent Skill (v2.0) for making 4K cinematic explainer videos via the Hybrid Path (Codex one-click setup + pure-code 3D/WebGL2 PBR shots + Remotion 4K vector UI + dual-track Arabic numeral 10ms silent-valley sync + zero-flicker headless rendering & 4-pillar automated QA gate).
---

# Hybrid Cinema Video Skill v2.0（AI 视频「混合路径」全流程开源 Skill）

把 **生成式/实拍电影质感**、**纯代码 3D/WebGL2 PBR 暗室镜头** 与 **代码级精准可控（Remotion 4K 矢量 UI + 双轨阿拉伯数字 10ms 静音谷锁帧）** 融合在同一条时间线上，从空白目录到 4K 成片与 30 秒局部热修一条龙跑通。

## v2.0 四项核心升级

1. **Codex 一键安装与目录初始化**（`scripts/install_to_codex.sh` + `scripts/init_episode.py`）：1 分钟挂载 `~/.agents/skills/hybrid-cinema-video-skill`、自动体检 4 项依赖、空目录 3 秒初始化标准剧集骨架；
2. **纯代码 3D/WebGL2 PBR 暗室镜头模板**（`templates/PureCode3DPBRStage.tsx` + `references/3d-webgl-pbr-shot-guide.md`）：高光精密金属/芯片镜头纯代码直出，0 外部素材、参数一行可热修；
3. **双轨字幕数字分离 + 10ms 静音谷对拍**（`scripts/align_subtitles_10ms.py` v2.0）：彻底分离 `tts_text`（语音读音）与 `display_lines`（4K 屏幕 100% 阿拉伯数字），自动拦截汉字读音数字泄露，并将切点精准吸附到 10ms 静音谷底；
4. **原生无头零闪字渲染 + 四项自动体检门禁**（`scripts/render_safe_4k.sh` + `scripts/qa_gate.py`）：锁死 Remotion 原生 `chrome-headless-shell --concurrency=4`，支持 `--frames` 30 秒局部增量热修与 4 项自动化全绿门禁（零闪字/零静止、纯黑 RGB(0,0,0) 与隐私码、`-14 LUFS` 响度与数字分离、四平台发布合规）。

---

## 核心四层混合架构（v2.0 升级四栏分流）

1. **L1 · 物理底片 / 纯代码 3D PBR 层**：自然光影交给无字底片（`seam_loop_plate.sh` 转 8s 回环）；精密芯片/机械奇观直接走 `PureCode3DPBRStage.tsx` 暗室三点布光。
2. **L2 · 清晰信息层（4K Vector Code HUD）**：Remotion/React + SVG 4K 矢量渲染，纯黑 `RGB(0,0,0)` 钛玻璃舞台，改字改时间只动一行参数。
3. **L3 · 光学融合层（Optical Blend）**：消除硬边贴纸感，暗房四角严格 `RGB(0,0,0)`、0 蓝紫底雾、0 私人侧边栏。
4. **L4 · 精准秒表总线（10ms Silent-Valley Master Bus）**：自然无变调原声（`pitch_rate=0`）+ 双轨阿拉伯数字字幕 + 10ms 静音谷切点 + `-14.0 LUFS / <= -1.0 dBTP` 广电母带。

---

## 四道生产门禁（严格先审后渲）

- **Gate 1 · 活人脚本与分镜确认**：正常人 1–2 句大白话起手，绝不粘 400 字长 PRD；先确认大纲、活人口播稿与视觉静帧，0 配音与渲染浪费；
- **Gate 2 · 自然原声 + 10ms 双轨对拍 + 样片实测**：验证 0 汉字数字泄露、0 爆音断字；
- **Gate 3 · 原生无头 4K 渲染与局部热修**：强制 `scripts/render_safe_4k.sh`（严禁系统 Google Chrome）；局部改动走 `--frames START-END --base prev.mp4` 30 秒增量替换；
- **Gate 4 · 四项自动化体检全绿（`scripts/qa_gate.py`）**：零闪字 / 纯黑零异常码 / `-14 LUFS` 与全阿拉伯数字 / 发布文案 0 违规命中。

---

## 内置脚本与参考文档索引

| 路径 | 用途 |
| :--- | :--- |
| `scripts/install_to_codex.sh` | `[v2.0]` Codex 一键挂入 `~/.agents/skills/` + 4 项环境体检 |
| `scripts/init_episode.py` | `[v2.0]` 空白目录 3 秒初始化标准剧集骨架 |
| `scripts/align_subtitles_10ms.py` | `[v2.0]` 双轨字幕数字分离 + 10ms 声学静音谷对齐 |
| `scripts/render_safe_4k.sh` | `[v2.0]` 原生 `chrome-headless-shell` 零闪字渲染 + 30 秒局部热修 |
| `scripts/qa_gate.py` | `[v2.0]` 4 项自动化出片体检门禁（闪字/纯黑与隐私码/响度与数字/合规） |
| `scripts/seam_loop_plate.sh` | 4–5s 底片转 8s 无缝呼吸回环 |
| `scripts/master_audio_lufs.sh` | 两遍 `-14.0 LUFS / -1.0 dBTP` 人声优先闪避母带 |
| `scripts/flicker_scan.py` | 4K 成片 A-B-A 闪字与静态帧扫描核心 |
| `templates/MonochromeGalleryStage.tsx` | `[v2.0]` 纯黑 `RGB(0,0,0)` 单色画廊组件样板 |
| `templates/PureCode3DPBRStage.tsx` | `[v2.0]` 纯代码 3D/WebGL2 PBR 暗室参数化镜头模板 |
| `references/3d-webgl-pbr-shot-guide.md` | `[v2.0]` 四栏镜头选型与纯代码 3D PBR 暗室布光规范 |
| `references/4-layer-hybrid-architecture.md` | 四层混合架构详述 |
| `references/8-engineering-rules.md` | 八条极简画廊工程标准 |
| `references/semantic-subtitle-and-pacing.md` | 中文语义断句与双轨数字规范 |
