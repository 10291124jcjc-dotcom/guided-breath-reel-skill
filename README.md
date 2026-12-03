# Guided Breath Reel Skill

An Agent Skill for **Antigravity** and **Claude Code** that generates viral, faceless **Guided Breathing Visualizer Reels** (`1080×1920`, `30fps`, `9:16` vertical, exact seamless infinite loop, `@thira.yoga_carolin` style) — **100% locally in pure Python with zero video-API fees**.

> **中文简介**：一款面向 Antigravity / Claude Code 的开源 Agent Skill。只需要一段呼吸节奏 JSON（4-7-8 助眠、4-4-4-4 方盒呼吸、生理叹息、三阶吸气等），即可纯代码本地生成 1080×1920 丝滑抗锯齿光效呼吸引导动画（居中发光球 + 滚动地形轨道 / 圆形表盘 + 液面填充发光肺部），并同步合成无缝循环的水晶颂钵和弦与柔和鼻息声景。**零视频模型抽卡费用，无需真人出镜。**

---

## Live Reference Demo — *4 · 7 · 8 Sleep Breath* (19s Seamless Loop, 1080×1920)

<p align="center">
  <img src="docs/demo_sleep_478.gif" alt="4-7-8 Sleep Breath Seamless Loop Demo" width="320" />
</p>

- **Full 1080p MP4 with Crystal Singing Bowl & Soft Breath Audio**: [`docs/demo_sleep_478.mp4`](docs/demo_sleep_478.mp4)
- **Full 19-Second Contact Sheet**:

<p align="center">
  <img src="docs/preview_contact_sheet.jpg" alt="19-Second Seamless Loop Contact Sheet" width="100%" />
</p>

---

## Features

- **Exact Seamless Infinite Loop (Visual + Audio)**: Designed for 500%+ watch-time mechanics (*"Save this for tonight · Let it loop 5 rounds"*). Both terrain scrolling, twinkling starfield, liquid lung ripples, periodic harmonic pads, and circular FFT stereo spa reverb wrap seamlessly across `T → 0`.
- **2 Visual Layouts × 4 Curated Wellness Themes**:
  - Layouts: `scrolling_terrain` (glowing center orb riding 2-tone past/future curve) and `clock_dial` (color-coded circular breath arc).
  - Themes: `midnight_starry`, `lavender_mist`, `mint_breeze`, `warm_sage`.
- **3 Ready-to-Run Presets Included**:
  - `examples/sleep_478/config.json` (`4-7-8 Sleep Breath`, 19s)
  - `examples/box_4444/config.json` (`Box Breathing 4-4-4-4`, 16s)
  - `examples/physiological_sigh/config.json` (`The Physiological Sigh`, 10s)
- **Zero Voiceover, Global Reach**: Minimal English/bilingual typography (`Palatino Italic + Segoe Light` editorial styling), ready for Instagram Reels, YouTube Shorts, TikTok, and X (`libx264` High / `yuv420p` + `aac`).

---

## Quick Start

### 1. Install in Antigravity / Claude Code

```text
Install this skill: https://github.com/10291124jcjc-dotcom/guided-breath-reel-skill
```

Then ask your agent:

```text
Use guided-breath-reel to generate a 12-second Clock Dial calm breathing reel in warm_sage theme (4s in, 2s hold, 6s out)
```

### 2. Run Locally

Requires **Python 3.10+** and **FFmpeg** on `PATH`.

```bash
git clone https://github.com/10291124jcjc-dotcom/guided-breath-reel-skill.git
cd guided-breath-reel-skill
pip install -r requirements.txt

# Fast 3-second 8-keyframe visual QA strip
python .agents/skills/guided-breath-reel/scripts/render_breath.py \
  --config examples/sleep_478/config.json \
  --out build/sleep_478_preview.mp4 \
  --keyframes-only

# Full 1080x1920 30fps seamless loop + singing-bowl audio + contact sheet
python .agents/skills/guided-breath-reel/scripts/render_breath.py \
  --config examples/sleep_478/config.json \
  --out build/sleep_478_1080p.mp4 \
  --sheet build/qa_full_sheet.jpg

# Automated H.264/AAC, seamless loop continuity & loudness verification
python .agents/skills/guided-breath-reel/scripts/qa_verify.py build/sleep_478_1080p.mp4
```

---

## Repository Structure

```text
guided-breath-reel-skill/
├── .agents/skills/guided-breath-reel/
│   ├── SKILL.md                         # 4-step Agent production SOP
│   ├── references/
│   │   └── breath_protocols.md          # 10 curated high-save breathwork protocols
│   └── scripts/
│       ├── breath_engine.py             # 1080x1920 anti-aliased glowing terrain, clock dial & lungs
│       ├── breath_audio.py              # Seamless circular-reverb singing bowl + breath foley DSP
│       ├── render_breath.py             # Multi-core CLI renderer + GIF & contact sheet export
│       └── qa_verify.py                 # Automated stream, seamless-loop MAE & loudness QA
├── examples/
│   ├── sleep_478/config.json            # 4-7-8 Sleep Breath (midnight_starry)
│   ├── box_4444/config.json             # 4-4-4-4 Box Breathing (warm_sage)
│   └── physiological_sigh/config.json   # Double-Inhale Sigh (mint_breeze)
├── docs/
│   ├── demo_sleep_478.mp4               # Full 1080p reference video with sound
│   ├── demo_sleep_478.gif               # Auto-playing README preview
│   └── preview_contact_sheet.jpg        # 1fps full-loop contact sheet
├── requirements.txt
└── LICENSE (MIT)
```

---

## License

MIT — free for personal and commercial use.
