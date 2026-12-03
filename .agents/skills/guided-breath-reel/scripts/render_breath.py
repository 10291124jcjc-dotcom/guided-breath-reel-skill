import argparse
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

from breath_engine import (
    W, H, THEMES, load_fonts, compile_breath_protocol,
    build_base_background, generate_stars, render_breath_frame
)
from breath_audio import synthesize_breath_audio

_CFG = None
_BG = None
_STARS = None
_FONTS = None
_PROTO = None


def _init_worker(cfg_json):
    global _CFG, _BG, _STARS, _FONTS, _PROTO
    if SCRIPTS_DIR not in sys.path:
        sys.path.insert(0, SCRIPTS_DIR)
    _CFG = json.loads(cfg_json)
    theme = THEMES.get(_CFG.get("theme", "midnight_starry"), THEMES["midnight_starry"])
    _BG = build_base_background(theme)
    _STARS = generate_stars(90, seed=_CFG.get("star_seed", 108))
    _FONTS = load_fonts()
    _PROTO = compile_breath_protocol(_CFG)


def _render_task(args):
    idx, t = args
    fr = render_breath_frame(t, _CFG, _BG, _STARS, _FONTS, _PROTO)
    return idx, fr.tobytes()


def main():
    parser = argparse.ArgumentParser(description="Guided Breathwork Visualizer Reel Renderer (1080x1920)")
    parser.add_argument("--config", required=True, help="Path to breath protocol config JSON")
    parser.add_argument("--out", required=True, help="Output 1080x1920 MP4 path")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--keyframes-only", action="store_true", help="Fast 8-keyframe visual QA strip only")
    parser.add_argument("--sheet", default=None, help="Optional 1fps contact sheet path (.jpg)")
    parser.add_argument("--gif", default=None, help="Optional README preview GIF path (.gif)")
    parser.add_argument("--mp3", default=None, help="Optional standalone MP3 preview path")
    parser.add_argument("--workers", type=int, default=min(8, max(2, (os.cpu_count() or 4) - 1)))
    args = parser.parse_args()

    t0 = time.time()
    with open(args.config, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    cfg_json = json.dumps(cfg)

    out_path = os.path.abspath(args.out)
    out_dir = os.path.dirname(out_path)
    os.makedirs(out_dir, exist_ok=True)

    proto = compile_breath_protocol(cfg)
    total_dur = proto[0]
    fps = args.fps
    n_frames = int(round(total_dur * fps))

    if args.keyframes_only:
        theme = THEMES.get(cfg.get("theme", "midnight_starry"), THEMES["midnight_starry"])
        bg = build_base_background(theme)
        stars = generate_stars(90, seed=cfg.get("star_seed", 108))
        fonts = load_fonts()
        sample_ts = np.linspace(0.0, total_dur * 0.92, 8)
        tw, th = 360, 640
        sheet = Image.new("RGB", (4 * tw, 2 * th), (10, 10, 18))
        draw = ImageDraw.Draw(sheet)
        for i, ts in enumerate(sample_ts):
            fr = render_breath_frame(float(ts), cfg, bg, stars, fonts, proto)
            im = Image.fromarray(fr).resize((tw, th), Image.Resampling.LANCZOS)
            x, y = (i % 4) * tw, (i // 4) * th
            sheet.paste(im, (x, y))
            draw.rectangle([x + 6, y + 6, x + 84, y + 30], fill=(0, 0, 0))
            draw.text((x + 12, y + 10), f"{ts:04.1f}s", fill=(255, 225, 80))
        qa_p = args.sheet or os.path.join(out_dir, "qa_keyframes.jpg")
        sheet.save(qa_p, quality=92)
        print(f"Saved 8-keyframe QA sheet -> {qa_p} in {time.time() - t0:.2f}s", flush=True)
        return

    wav_path = os.path.splitext(out_path)[0] + "_audio.wav"
    print(f"1/4 Synthesizing seamless crystal singing-bowl & breath audio ({total_dur:.2f}s)...", flush=True)
    astats = synthesize_breath_audio(cfg, wav_path)
    print(f"    Audio OK: dur={astats['duration']:.2f}s | RMS={astats['rms_db']:.1f} dBFS | Peak={astats['peak_db']:.1f} dBFS", flush=True)

    if args.mp3:
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", wav_path, "-acodec", "libmp3lame", "-q:a", "2", args.mp3],
            check=True
        )

    print(f"2/4 Rendering {n_frames} frames ({total_dur:.1f}s @ {fps}fps, 1080x1920, {args.workers} workers)...", flush=True)
    ff_log_path = os.path.join(out_dir, "ffmpeg_breath.log")
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "pipe:0",
        "-i", wav_path,
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.0", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart",
        "-shortest",
        out_path,
    ]
    ff_log = open(ff_log_path, "wb")
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=ff_log)

    tasks = [(i, i / fps) for i in range(n_frames)]
    qa_frames = {}
    t_ren = time.time()
    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker, initargs=(cfg_json,)) as ex:
        for idx, raw_bytes in ex.map(_render_task, tasks, chunksize=8):
            proc.stdin.write(raw_bytes)
            if idx % fps == 0:
                sec = idx // fps
                im = Image.frombytes("RGB", (W, H), raw_bytes).resize((270, 480), Image.Resampling.LANCZOS)
                qa_frames[sec] = im
            if (idx + 1) % 120 == 0 or idx == n_frames - 1:
                print(f"    Rendered {idx + 1}/{n_frames} frames ({time.time() - t_ren:.1f}s)", flush=True)

    proc.stdin.close()
    ret = proc.wait()
    ff_log.close()
    if ret != 0:
        with open(ff_log_path, "r", encoding="utf-8", errors="ignore") as f:
            raise RuntimeError(f"FFmpeg failed ({ret}):\n{f.read()[-1000:]}")
    os.remove(ff_log_path)

    if args.sheet:
        print(f"3/4 Building 1fps full contact sheet -> {args.sheet}", flush=True)
        os.makedirs(os.path.dirname(os.path.abspath(args.sheet)), exist_ok=True)
        secs = sorted(qa_frames.keys())
        cols = 5 if len(secs) <= 15 else 7
        rows = math.ceil(len(secs) / cols)
        tw, th = 270, 480
        sheet = Image.new("RGB", (cols * tw, rows * th), (12, 12, 22))
        draw = ImageDraw.Draw(sheet)
        for i, s in enumerate(secs):
            x, y = (i % cols) * tw, (i // cols) * th
            sheet.paste(qa_frames[s], (x, y))
            draw.rectangle([x + 4, y + 4, x + 52, y + 22], fill=(0, 0, 0))
            draw.text((x + 8, y + 6), f"{s:02d}s", fill=(255, 225, 80))
        sheet.save(args.sheet, quality=92)

    if args.gif:
        print(f"    Exporting smooth README preview GIF -> {args.gif}", flush=True)
        os.makedirs(os.path.dirname(os.path.abspath(args.gif)), exist_ok=True)
        gif_cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", out_path,
            "-vf", "fps=10,scale=270:480:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3",
            "-loop", "0",
            args.gif,
        ]
        subprocess.run(gif_cmd, check=True)

    if os.path.exists(wav_path):
        os.remove(wav_path)

    size_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"4/4 DONE in {time.time() - t0:.1f}s | {out_path} ({size_mb:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
