---
name: guided-breath-reel
description: >-
  End-to-end pure-code production pipeline for viral faceless Guided Breathing Visualizer Reels
  (1080x1920 vertical, 30fps, 8–20s exact seamless infinite loop, @thira.yoga_carolin style).
  Generates anti-aliased glowing scrolling breath terrain or circular clock dial layouts,
  anatomical liquid-wave filling lungs, editorial serif typography, and seamlessly looped
  Himalayan crystal singing-bowl + soft organic breath foley stereo audio — 100% locally in
  Python with zero video-API fees.
---

# Guided Breath Reel — Seamless Breathing Visualizer Pipeline

Turn **any JSON breath protocol** (4-7-8 Sleep, Box Breathing 4-4-4-4, Physiological Sigh, Sip-Sip-Sip 3-6, Clock Dial, or custom rhythms) into a viral, social-ready **1080×1920 (30fps, H.264 + AAC)** seamless infinite-loop breathing visualizer Reel — **100% locally in pure Python, zero AI video spend, ~25 seconds render time**.

---

## Why This Format Drives Massive Rewatch & Save Rates

1. **500%–1,000% Rewatch Mechanics**: A single breathing cycle lasts `9–19 seconds` and loops seamlessly frame-for-frame AND audio-reverb-for-audio-reverb. Pairing it with *"Save this for tonight · Let it loop for 5 rounds"* turns a short Reel into a pocket sleep/anxiety tool.
2. **Zero Voiceover, Zero Filming**: No face required, fewer than 20 words on screen, universal across all languages and time zones.
3. **2-Tone Visual Foresight**: The glowing orb stays horizontally locked at center (`x = 540`) while the breath terrain scrolls underneath it — left side glows warm amber/accent (completed), right side stays soft cool muted (upcoming), eliminating cognitive load.
4. **Circular Reverb Audio Loop**: Ambient harmonic pads snap to exact integer loop cycles and stereo spa reverb tails wrap circularly (`T → 0`), guaranteeing zero audible seam across infinite rounds.

---

## Mandatory 4-Step Production Workflow

### Step 1: Select Protocol, Layout & Aesthetic Theme
Consult `references/breath_protocols.md` (or create a custom JSON config modeled on `examples/sleep_478/config.json`):
- **Layouts (`layout`)**:
  - `"scrolling_terrain"` — Centered glowing orb riding an infinitely scrolling breath curve above glowing liquid-fill lungs.
  - `"clock_dial"` — Color-coded circular breath arc dial encircling the glowing lungs.
- **Built-In Themes (`theme`)**:
  - `"midnight_starry"` — Deep twilight starry sky + warm gold orb + peach-to-violet glowing lungs *(best for sleep / night insomnia)*
  - `"lavender_mist"` — Soft pastel lilac background + deep violet orb *(best for calm / nervous system reset)*
  - `"mint_breeze"` — Cool eucalyptus teal gradient + coral orb *(best for daytime focus / panic relief)*
  - `"warm_sage"` — Organic cream linen + terracotta & sage *(best for morning / box breathing)*
- **Curve Types per Phase (`curve`)**: `"sine"` (smooth organic hill), `"hold"` (still plateau), `"linear_soft"` (gentle slide out), `"sip_steps"` (rounded multi-step inhale/exhale with `"steps": 2` or `3`).

### Step 2: Fast 8-Keyframe Visual QA (<4s)
Always inspect typography spacing, orb clearance, and lung liquid clipping BEFORE rendering the full video:

```bash
python .agents/skills/guided-breath-reel/scripts/render_breath.py \
  --config examples/<topic>/config.json \
  --out examples/<topic>/build/preview.mp4 \
  --keyframes-only
```

Inspect `examples/<topic>/build/qa_keyframes.jpg` and verify zero text overlap, clean margins, and harmonious palette contrast.

### Step 3: Full Multi-Core 1080p Render + Synced Seamless Audio (~25s)

```bash
python .agents/skills/guided-breath-reel/scripts/render_breath.py \
  --config examples/<topic>/config.json \
  --out examples/<topic>/build/<topic>_1080p.mp4 \
  --sheet examples/<topic>/build/qa_full_sheet.jpg \
  --gif examples/<topic>/build/preview.gif
```

### Step 4: Mandatory Automated QA + Direct Audio Listen
Run the bundled validator to verify social compatibility (`1080×1920`, `H.264 High / yuv420p`, `AAC 44.1kHz stereo`), seamless loop frame continuity (`frame 0 vs frame N-1`), and gentle soothing loudness (`-24` to `-14 dBFS`, zero clipping):

```bash
python .agents/skills/guided-breath-reel/scripts/qa_verify.py \
  examples/<topic>/build/<topic>_1080p.mp4
```

Then publish with a save-oriented caption (e.g., *"Save this for when your mind won't switch off. Let it loop for 5 rounds."*).
