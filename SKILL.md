---
name: hybrid-cinema-video-skill
description: Production-grade Agent Skill for making 4K cinematic explainer videos via the 4-Layer Hybrid Path (AI/real cinema plates + Remotion 4K vector code UI + optical blending + 10ms acoustic voice-to-frame sync). Use when creating high-retention deep-dive tech/knowledge videos that combine film-grade visuals with zero-typo programmable typography, zero-flicker 4K rendering, and broadcast -14 LUFS audio mastering.
---

# Hybrid Cinema Video Skill（AI 视频「混合路径」全流程开源 Skill）

把 **生成式/实拍电影质感** 与 **代码级精准可控（Remotion 4K 矢量 UI + 10ms 声画锁帧）** 融合在同一条时间线上，解决“纯生成改字整段重来”与“纯代码塑料感/PPT感”两大痛点。

## 何时调用本 Skill

- 制作 3–8 分钟高完播、高收藏的深度科普、产品拆解或技术讲演视频（4:3 4K `2880×2160` 或 16:9 4K）；
- 需要把真实电影光影底片、一手网页/源码证据、4K 矢量交互图表、自然原声与精确字幕无缝融合；
- 需要严格执行「先审后渲」门禁、零闪烁 4K 渲染、中文语义断句 100% 逐字对齐与 `-14 LUFS` 广电响度母带。

---

## 核心四层混合架构（详情读 `references/4-layer-hybrid-architecture.md`）

1. **L1 · 物理底片层（Cinema Plate）**：交给视频生成模型或实拍空镜。**铁律：提示词严格禁止出现任何文字和 UI 按钮**，全部算力砸在自然光影、材质、火焰、云海与物理景深；4–5s 短素材用 `scripts/seam_loop_plate.sh` 预处理为 8s 无缝呼吸回环。
2. **L2 · 清晰信息层（4K Vector Code HUD）**：交给 Remotion/React + SVG 实时绘制。所有大字标题、数据曲线、交互窗口与源码展示全部 4K 矢量渲染，放大不糊；改错字、换数字、调停顿只改一行代码，底层电影画面纹丝不动。
3. **L3 · 光学融合层（Optical Blend）**：消除硬边贴纸感。统一冷暖色温基准，暗房舞台四周柔光渐隐、暖纸舞台四角校平纯白叠加 `mix-blend-mode: multiply`，轻覆胶片颗粒与暗角让代码长进光影。
4. **L4 · 精准秒表总线（10ms Timecode Master Bus）**：先录自然无变调原声，再用 `scripts/align_subtitles_10ms.py` 按 10ms 声波精扫并按中文语义切分 100% 逐字字幕与 30fps 精确帧号，驱动人声、字幕、运镜与拟音 0 误差锁帧。

---

## 四道生产门禁（严格执行，杜绝盲目返工）

### Gate 1 · 极致人话脚本与视觉分镜确认
- 嘴上全说朋友聊天感人话（每句 10–20 字、禁用黑话连环砸脸、每章配生活类比），专业参数与硬货留在 4K 代码 UI 画面里；
- 产出一份完整分镜节拍表，确认 **单拍 ≤3.5s、相邻拍运镜不撞招、无外挂 45° 丑黑折线框**；
- 必须等创作者拍板脚本与分镜后再进入配音与视觉制作。

### Gate 2 · 30 秒高能快拍开场样片（≥12 拍）
- 先做前 30 秒原生 4K 样片（平均 `2.4–2.8s/拍`，第 4.5–5s 律动起势，关键落地金句前 `0.4s` BGM 全抽空）；
- 跑 `scripts/flicker_scan.py` 检查 0 闪烁 + 0 静止帧，并**亲耳复听音频**确认 0 吞字、0 断口；
- 样片节奏与视觉美学确认后再进入全片。

### Gate 3 · 全片单色画廊统一审校 + 4K 无闪烁渲染
- 遵循 `references/8-engineering-rules.md`：**纯黑暗房 `#030304`/`#08080A` × 暖亚麻 `#DBD2C5` 双舞台**，全片禁用五颜六色彩虹描边、廉价霓虹胶囊与非必要 macOS 红黄绿灯窗壳，仅用 `1px rgba(255,255,255,0.12)` 发丝细线 + 瓷白 `#F4F3EF` + 哑光香槟金 `#B89B72`；
- 字幕严格执行 `references/semantic-subtitle-and-pacing.md`：**100.0% 与口播逐字一致 + 严守中文语义边界断句**（绝不把“五分钟”拆成“五分 / 钟”）；
- 渲染必须使用 Remotion 原生 `chrome-headless-shell`（macOS 严禁 `--browser-executable Google Chrome` 防字形闪烁），并用 `scripts/master_audio_lufs.sh` 统一至 `-14.0 LUFS / TP ≤ -1.0 dBTP`。

### Gate 4 · 交付自检清单
1. `scripts/flicker_scan.py`：UI / 字体 / 字幕区 **0 闪烁**、1fps 连续静止帧 **= 0 秒**；
2. `scripts/align_subtitles_10ms.py --verify`：口播原文去标点 == 全片字幕拼接去空格 **100.000% 相等**且无语义拆词；
3. **所有 BGM 抽空点前后 5 秒亲耳复听**（不迷信纯 dB 检测），确保零吞字、零爆音；
4. 关键画廊卡片与结尾品牌落版做 **像素中心对称校验**，确保视觉居中无偏斜。

---

## 内置脚本与参考文档索引

| 路径 | 用途 |
| :--- | :--- |
| `references/4-layer-hybrid-architecture.md` | 四层混合架构详述与镜头选型三栏决策表 |
| `references/8-engineering-rules.md` | 八条极简画廊工程标准（可直接喂给 AI 当系统约束） |
| `references/semantic-subtitle-and-pacing.md` | 中文语义断句规则、100% 逐字核验与弹性语速曲线 |
| `scripts/align_subtitles_10ms.py` | 10ms 声波精扫对齐 + 中文语义字幕切分与 100% 逐字校验 |
| `scripts/seam_loop_plate.sh` | 4–5 秒底片转 8 秒无缝呼吸回环 + 可选暖纸纯白校平 |
| `scripts/master_audio_lufs.sh` | 两遍 `-14.0 LUFS / -1.0 dBTP` 广电母带 + 人声闪避模板 |
| `scripts/flicker_scan.py` | 4K 成片帧差闪烁扫描与静态帧体检脚本 |
| `templates/MonochromeGalleryStage.tsx` | Remotion 极简单色画廊组件样板（双舞台/滑杆融合/引导推镜/绝对居中落版） |
