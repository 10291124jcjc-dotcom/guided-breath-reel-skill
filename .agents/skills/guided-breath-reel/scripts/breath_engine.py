import math
import os
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920

# Curated high-craft wellness color palettes (RGB)
THEMES = {
    "midnight_starry": {
        "bg_top": (16, 17, 44),
        "bg_mid": (30, 30, 74),
        "bg_bot": (15, 17, 42),
        "stars": True,
        "title": (238, 232, 255),
        "subtitle": (166, 162, 206),
        "track_past": (246, 185, 62),
        "track_future": (122, 126, 186),
        "area_past": (58, 54, 118),
        "area_future": (38, 38, 86),
        "orb_core": (250, 194, 72),
        "orb_ring": (255, 246, 224),
        "orb_glow": (252, 196, 84),
        "lung_outline": (230, 220, 255),
        "lung_glow": (184, 165, 245),
        "lung_fill_bot": (245, 184, 120),
        "lung_fill_top": (205, 166, 245),
        "lung_dash": (132, 126, 178),
        "prompt_inhale": (248, 194, 78),
        "prompt_hold": (212, 196, 255),
        "prompt_exhale": (240, 236, 255),
        "subprompt": (172, 168, 210),
        "watermark": (195, 192, 228),
        "is_dark": True,
    },
    "lavender_mist": {
        "bg_top": (236, 232, 252),
        "bg_mid": (244, 240, 255),
        "bg_bot": (228, 224, 246),
        "stars": False,
        "title": (62, 52, 102),
        "subtitle": (118, 110, 156),
        "track_past": (138, 92, 218),
        "track_future": (182, 174, 218),
        "area_past": (214, 202, 248),
        "area_future": (228, 222, 248),
        "orb_core": (146, 98, 226),
        "orb_ring": (255, 255, 255),
        "orb_glow": (165, 125, 238),
        "lung_outline": (92, 76, 146),
        "lung_glow": (186, 164, 236),
        "lung_fill_bot": (196, 168, 248),
        "lung_fill_top": (228, 210, 255),
        "lung_dash": (152, 140, 192),
        "prompt_inhale": (124, 78, 204),
        "prompt_hold": (92, 82, 146),
        "prompt_exhale": (72, 62, 118),
        "subprompt": (122, 114, 158),
        "watermark": (132, 124, 166),
        "is_dark": False,
    },
    "mint_breeze": {
        "bg_top": (214, 240, 242),
        "bg_mid": (192, 230, 236),
        "bg_bot": (168, 214, 224),
        "stars": False,
        "title": (32, 78, 94),
        "subtitle": (78, 124, 138),
        "track_past": (236, 116, 74),
        "track_future": (130, 178, 190),
        "area_past": (174, 216, 224),
        "area_future": (184, 222, 230),
        "orb_core": (240, 112, 68),
        "orb_ring": (255, 252, 246),
        "orb_glow": (246, 142, 98),
        "lung_outline": (245, 252, 255),
        "lung_glow": (212, 242, 248),
        "lung_fill_bot": (146, 212, 224),
        "lung_fill_top": (210, 242, 246),
        "lung_dash": (132, 182, 194),
        "prompt_inhale": (34, 88, 106),
        "prompt_hold": (206, 98, 62),
        "prompt_exhale": (34, 88, 106),
        "subprompt": (72, 118, 132),
        "watermark": (74, 116, 130),
        "is_dark": False,
    },
    "warm_sage": {
        "bg_top": (245, 241, 232),
        "bg_mid": (240, 236, 224),
        "bg_bot": (232, 226, 212),
        "stars": False,
        "title": (66, 72, 54),
        "subtitle": (122, 126, 108),
        "track_past": (196, 124, 86),
        "track_future": (164, 172, 148),
        "area_past": (226, 214, 196),
        "area_future": (228, 224, 212),
        "orb_core": (202, 122, 82),
        "orb_ring": (255, 252, 246),
        "orb_glow": (218, 146, 104),
        "lung_outline": (86, 92, 74),
        "lung_glow": (186, 192, 168),
        "lung_fill_bot": (216, 170, 136),
        "lung_fill_top": (176, 198, 164),
        "lung_dash": (146, 150, 132),
        "prompt_inhale": (168, 98, 62),
        "prompt_hold": (94, 114, 78),
        "prompt_exhale": (68, 74, 56),
        "subprompt": (122, 126, 108),
        "watermark": (132, 136, 118),
        "is_dark": False,
    },
}


def _find_font(candidates, size):
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def load_fonts():
    serif_italic = [
        r"C:\Windows\Fonts\palai.ttf",
        r"C:\Windows\Fonts\georgiai.ttf",
        r"C:\Windows\Fonts\timesi.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
        "/System/Library/Fonts/Supplemental/Georgia Italic.ttf",
    ]
    sans_light = [
        r"C:\Windows\Fonts\segoeuil.ttf",
        r"C:\Windows\Fonts\calibril.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    sans_reg = [
        r"C:\Windows\Fonts\segoeuisl.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    return {
        "title": _find_font(serif_italic, 74),
        "subtitle": _find_font(sans_light, 34),
        "track_lbl": _find_font(serif_italic, 40),
        "prompt": _find_font(serif_italic, 64),
        "subprompt": _find_font(sans_light, 32),
        "counter": _find_font(sans_reg, 30),
        "watermark": _find_font(sans_reg, 26),
    }


def smoothstep(u):
    u = max(0.0, min(1.0, float(u)))
    return u * u * (3.0 - 2.0 * u)


def ease_in_out_sine(u):
    u = max(0.0, min(1.0, float(u)))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def compile_breath_protocol(config):
    """
    Compiles a JSON breath protocol into an exact periodic curve evaluator eval_level(t_mod)
    and phase lookup get_phase(t_mod), guaranteeing exact seamless looping at t=0 and t=duration.
    """
    phases = config["phases"]
    t_acc = 0.0
    compiled = []
    for ph in phases:
        dur = float(ph["duration"])
        compiled.append({
            **ph,
            "t0": t_acc,
            "t1": t_acc + dur,
            "dur": dur,
            "start_level": float(ph.get("start_level", 0.0)),
            "end_level": float(ph.get("end_level", 1.0)),
        })
        t_acc += dur
    total_dur = t_acc

    def get_phase(t):
        tm = t % total_dur
        for ph in compiled:
            if ph["t0"] <= tm < ph["t1"]:
                return ph, (tm - ph["t0"]) / max(ph["dur"], 1e-6), tm
        return compiled[-1], 1.0, tm

    def eval_level(t):
        ph, u, _ = get_phase(t)
        ptype = ph.get("curve", ph["type"])
        s0, s1 = ph["start_level"], ph["end_level"]
        if ptype == "hold":
            # Tiny gentle breathing stillness shimmer at plateau
            return s0
        elif ptype == "sip_steps":
            # N crisp rounded staircase steps (like Sip, sip, sip!)
            steps = int(ph.get("steps", 3))
            sf = u * steps
            si = min(steps - 1, int(sf))
            lu = sf - si
            # Rise smoothly in first 58% of each step, settle cleanly for 42%
            rise = ease_in_out_sine(min(1.0, lu / 0.58))
            frac = (si + rise) / steps
            return s0 + (s1 - s0) * frac
        elif ptype == "linear_soft":
            # Softened corner ramp for smooth scrolling terrain glide
            return s0 + (s1 - s0) * (0.20 * ease_in_out_sine(u) + 0.80 * u)
        else:
            # Classic organic sine ease for inhale/exhale
            return s0 + (s1 - s0) * ease_in_out_sine(u)

    return total_dur, compiled, get_phase, eval_level


def build_base_background(theme_dict):
    """Precomputes smooth 1080x1920 vertical + subtle radial ambient backdrop."""
    bg = np.zeros((H, W, 3), dtype=np.float32)
    t_c = np.array(theme_dict["bg_top"], dtype=np.float32)
    m_c = np.array(theme_dict["bg_mid"], dtype=np.float32)
    b_c = np.array(theme_dict["bg_bot"], dtype=np.float32)

    ys = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    upper = ys < 0.48
    u1 = np.clip(ys / 0.48, 0.0, 1.0)
    u2 = np.clip((ys - 0.48) / 0.52, 0.0, 1.0)
    grad = np.where(upper, t_c * (1.0 - u1) + m_c * u1, m_c * (1.0 - u2) + b_c * u2)
    bg[:, :, :] = grad[:, None, :]

    # Soft central radial ambient glow behind terrain & lungs
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (W * 0.65)
    dy = (yy - H * 0.42) / (H * 0.45)
    rad = np.exp(-(dx * dx + dy * dy) * 1.4)
    if theme_dict["is_dark"]:
        bg += rad[:, :, None] * np.array([16.0, 15.0, 38.0], dtype=np.float32)
    else:
        bg += rad[:, :, None] * np.array([8.0, 8.0, 10.0], dtype=np.float32)

    return np.clip(bg, 0, 255).astype(np.uint8)


def generate_stars(n=90, seed=108):
    rng = np.random.default_rng(seed)
    xs = rng.uniform(25, W - 25, n)
    ys = rng.uniform(40, H - 60, n)
    rs = rng.choice([1.4, 2.0, 2.8, 3.4], size=n, p=[0.45, 0.30, 0.18, 0.07])
    phases = rng.uniform(0, 2 * math.pi, n)
    freqs = rng.choice([1, 2, 3], size=n, p=[0.5, 0.35, 0.15])  # integer cycles -> exact loop!
    return list(zip(xs, ys, rs, phases, freqs))


def _lung_polygon_points(cx, cy, scale, side=1):
    """
    Smooth anatomical lung lobe closed contour (side=-1 left lobe, side=+1 right lobe)
    crafted to match Carolin's graceful teardrop silhouette with subtle cardiac notch.
    """
    # Normalized right-lobe control contour around (0, 0)
    # Top apex near trachea -> outer rib curve -> rounded diaphragm base -> inner mediastinum edge
    raw = [
        (0.14, -0.78),
        (0.32, -0.72),
        (0.56, -0.52),
        (0.76, -0.22),
        (0.90,  0.14),
        (0.96,  0.50),
        (0.93,  0.76),
        (0.80,  0.88),
        (0.56,  0.86),
        (0.30,  0.76),
        (0.16,  0.64),
        (0.12,  0.42),
        (0.12,  0.08),
        (0.11, -0.34),
        (0.11, -0.66),
    ]
    # Catmull-Rom closed spline interpolation for silky curves
    pts = np.array([(x * side, y) for (x, y) in raw], dtype=np.float64)
    n = len(pts)
    dense = []
    sub = 10
    for i in range(n):
        p0 = pts[(i - 1) % n]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n]
        for k in range(sub):
            s = k / sub
            s2, s3 = s * s, s * s * s
            val = 0.5 * (
                (2.0 * p1)
                + (-p0 + p2) * s
                + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * s2
                + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * s3
            )
            dense.append((cx + val[0] * scale, cy + val[1] * scale))
    return np.array(dense, dtype=np.int32)


def draw_glowing_lungs(canvas_rgb, cx, cy, base_scale, fill_level, t_norm, theme, dash_levels=(0.33, 0.67)):
    """
    Draws the lower-center anatomical vector lungs with:
      - Subtle breathing expansion synced to fill_level
      - Rippling sunset-gold-to-lavender liquid gradient clipped cleanly inside both lobes
      - Optional dashed capacity lines inside the lobes
      - Ribbed trachea + branching bronchi
      - Soft Gaussian outer bloom aura
    """
    # Subtle expansion (0.975 -> 1.045)
    sc = base_scale * (0.975 + 0.070 * fill_level)
    left_poly = _lung_polygon_points(cx, cy, sc, side=-1)
    right_poly = _lung_polygon_points(cx, cy, sc, side=+1)

    # Bounding box for fast localized compositing & bloom
    pad = 120
    x0 = max(0, int(cx - sc * 1.15 - pad))
    x1 = min(W, int(cx + sc * 1.15 + pad))
    y0 = max(0, int(cy - sc * 1.25 - pad))
    y1 = min(H, int(cy + sc * 1.05 + pad))
    bw, bh = x1 - x0, y1 - y0

    lp = left_poly - np.array([x0, y0])
    rp = right_poly - np.array([x0, y0])

    # 1. Lung interior mask (anti-aliased via 2x supersampling)
    mask = np.zeros((bh, bw), dtype=np.uint8)
    cv2.fillPoly(mask, [lp, rp], 255, lineType=cv2.LINE_AA)

    # 2. Rippling liquid wave surface inside the lungs!
    lung_top_y = int(cy - sc * 0.78) - y0
    lung_bot_y = int(cy + sc * 0.88) - y0
    span_y = max(1, lung_bot_y - lung_top_y)
    # Surface y rises from bottom -> top as fill_level goes 0 -> 1
    surf_y_base = lung_bot_y - fill_level * span_y * 0.94

    xx = np.arange(bw, dtype=np.float32)
    wave_amp = 6.5 * math.sin(fill_level * math.pi)  # gentle wave when partially filled, flat at empty/full
    wave_y = surf_y_base + wave_amp * np.sin(xx * 0.028 + t_norm * 2.0 * math.pi * 2.0)

    yy = np.arange(bh, dtype=np.float32)[:, None]
    # Soft 3px anti-aliased meniscus edge
    liq_alpha = np.clip((yy - wave_y[None, :]) / 3.0 + 0.5, 0.0, 1.0)
    liq_mask = liq_alpha * (mask.astype(np.float32) / 255.0)

    # Vertical gradient inside liquid (warm peach-gold bottom -> dreamy pastel violet top)
    gy = np.clip((yy - lung_top_y) / span_y, 0.0, 1.0)
    c_top = np.array(theme["lung_fill_top"], dtype=np.float32)
    c_bot = np.array(theme["lung_fill_bot"], dtype=np.float32)
    liq_col = c_top * (1.0 - gy[:, :, None]) + c_bot * gy[:, :, None]

    # Subtle bright meniscus highlight band right along the top liquid edge
    meniscus = np.exp(-((yy - wave_y[None, :]) / 5.5) ** 2) * (mask.astype(np.float32) / 255.0) * (1.0 if fill_level > 0.03 else 0.0)
    liq_col = np.clip(liq_col + meniscus[:, :, None] * 42.0, 0, 255)

    roi = canvas_rgb[y0:y1, x0:x1].astype(np.float32)
    # Subtle dark translucent lung cavity background before liquid fills
    cav_col = np.array([22, 22, 54], dtype=np.float32) if theme["is_dark"] else np.array([248, 246, 255], dtype=np.float32)
    m_f = (mask.astype(np.float32) / 255.0)[:, :, None]
    roi = roi * (1.0 - m_f * 0.42) + cav_col * (m_f * 0.42)
    # Blend liquid inside lungs
    lm3 = liq_mask[:, :, None] * 0.94
    roi = roi * (1.0 - lm3) + liq_col * lm3

    # 3. Subtle dashed capacity guide lines inside lung lobes
    if dash_levels:
        dash_layer = np.zeros((bh, bw, 3), dtype=np.uint8)
        dcol = tuple(int(c) for c in theme["lung_dash"])
        for dl in dash_levels:
            dy_line = int(lung_bot_y - dl * span_y * 0.94)
            for dx_s in range(10, bw - 10, 26):
                cv2.line(dash_layer, (dx_s, dy_line), (min(bw - 1, dx_s + 13), dy_line), dcol, 2, cv2.LINE_AA)
        d_mask = (np.max(dash_layer, axis=2) > 0).astype(np.float32) * (mask.astype(np.float32) / 255.0) * 0.55
        roi = roi * (1.0 - d_mask[:, :, None]) + dash_layer.astype(np.float32) * d_mask[:, :, None]

    # 4. Crisp vector outline + trachea + bronchi + outer bloom!
    line_layer = np.zeros((bh, bw, 3), dtype=np.uint8)
    ocol = tuple(int(c) for c in theme["lung_outline"])
    bg_cut = tuple(int(c) for c in (theme["bg_bot"] if theme["is_dark"] else theme["bg_mid"]))

    # Outer lung silhouettes
    cv2.polylines(line_layer, [lp, rp], True, ocol, 7, cv2.LINE_AA)

    # Trachea tube & branching bronchi (centered at cx - x0)
    tcx = int(cx - x0)
    tr_top = int(cy - sc * 1.18) - y0
    tr_bif = int(cy - sc * 0.34) - y0
    tr_hw = int(sc * 0.088)

    # Carve clean trachea/bronchi channel over lung liquid so trachea sits cleanly in front
    tr_pts_l = np.array([
        [tcx - tr_hw, tr_top],
        [tcx - tr_hw, tr_bif],
        [int(tcx - sc * 0.44), int(cy + sc * 0.24) - y0],
        [int(tcx - sc * 0.38), int(cy + sc * 0.30) - y0],
        [tcx, tr_bif + int(sc * 0.14)],
        [int(tcx + sc * 0.38), int(cy + sc * 0.30) - y0],
        [int(tcx + sc * 0.44), int(cy + sc * 0.24) - y0],
        [tcx + tr_hw, tr_bif],
        [tcx + tr_hw, tr_top],
    ], dtype=np.int32)

    # Fill trachea interior with deep background so bronchi cut cleanly across the liquid!
    tr_mask = np.zeros((bh, bw), dtype=np.uint8)
    cv2.fillPoly(tr_mask, [tr_pts_l], 255, lineType=cv2.LINE_AA)
    tm3 = (tr_mask.astype(np.float32) / 255.0)[:, :, None]
    roi = roi * (1.0 - tm3 * 0.92) + np.array(bg_cut, dtype=np.float32) * (tm3 * 0.92)

    # Outline trachea & bronchi
    cv2.polylines(line_layer, [tr_pts_l], False, ocol, 6, cv2.LINE_AA)
    # Little larynx crown at very top of trachea
    cv2.ellipse(line_layer, (tcx, tr_top + 6), (tr_hw + 5, 11), 0, 0, 180, ocol, 5, cv2.LINE_AA)
    # Ribbed cartilage rings along trachea!
    for ry in range(tr_top + 28, tr_bif - 8, 22):
        cv2.line(line_layer, (tcx - tr_hw + 5, ry), (tcx + tr_hw - 5, ry), ocol, 5, cv2.LINE_AA)

    # Soft luminous aura bloom around lung outline (stronger when full!)
    glow_strength = (0.58 + 0.32 * fill_level) if theme["is_dark"] else 0.25
    bloom = cv2.GaussianBlur(line_layer.astype(np.float32), (0, 0), sigmaX=16, sigmaY=16)
    glow_tint = np.array(theme["lung_glow"], dtype=np.float32) / 255.0
    if theme["is_dark"]:
        roi = np.clip(roi + bloom * glow_tint * glow_strength * 1.35, 0, 255)
    else:
        roi = roi * (1.0 - np.clip(bloom / 255.0 * 0.22, 0, 0.3)) + np.array(theme["lung_glow"], dtype=np.float32) * np.clip(bloom / 255.0 * 0.22, 0, 0.3)

    # Composite sharp outline on top
    ol_alpha = np.clip(np.max(line_layer, axis=2).astype(np.float32) / 255.0, 0.0, 1.0)[:, :, None]
    roi = roi * (1.0 - ol_alpha) + line_layer.astype(np.float32) * ol_alpha

    canvas_rgb[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)


def draw_scrolling_terrain(canvas_rgb, t, total_dur, phases, eval_level, theme, fonts):
    """
    Upper-center scrolling 2-tone breath terrain:
      - Orb stays horizontally centered at x = 540, riding y = terrain_y(t)
      - Terrain scrolls seamlessly right-to-left with period = total_dur
      - Left of orb (breathed): glowing warm gold + translucent gradient area
      - Right of orb (upcoming): soft muted lavender + anticipation labels
    """
    y_bot = 925.0
    y_top = 605.0
    y_base_floor = 1018.0
    cx = W // 2
    # Horizontal scrolling speed: 12.0 seconds spans the full 1080px screen width (~90 px/sec)
    px_per_sec = 92.0

    # Sample terrain polyline across entire screen width (every 4px for silky smoothness)
    xs = np.arange(0, W + 4, 4, dtype=np.float64)
    ts = t + (xs - cx) / px_per_sec
    ys = np.array([y_bot - eval_level(ti) * (y_bot - y_top) for ti in ts], dtype=np.float64)

    orb_y = y_bot - eval_level(t) * (y_bot - y_top)

    # 1. Translucent area fill under left (past) and right (future) terrain with vertical fade to y_base_floor!
    mid_i = int(np.argmin(np.abs(xs - cx)))
    y_min_a = int(y_top - 40)
    y_max_a = int(y_base_floor + 4)
    ah = y_max_a - y_min_a
    area_roi = canvas_rgb[y_min_a:y_max_a, :].astype(np.float32)

    # Build left & right area masks
    m_left = np.zeros((ah, W), dtype=np.uint8)
    pts_l = np.vstack([
        np.column_stack([xs[:mid_i + 1], ys[:mid_i + 1] - y_min_a]),
        [[xs[mid_i], ah - 1], [0, ah - 1]]
    ]).astype(np.int32)
    cv2.fillPoly(m_left, [pts_l], 255, lineType=cv2.LINE_AA)

    m_right = np.zeros((ah, W), dtype=np.uint8)
    pts_r = np.vstack([
        np.column_stack([xs[mid_i:], ys[mid_i:] - y_min_a]),
        [[W - 1, ah - 1], [xs[mid_i], ah - 1]]
    ]).astype(np.int32)
    cv2.fillPoly(m_right, [pts_r], 255, lineType=cv2.LINE_AA)

    # Vertical fade alpha (richer near the curve, dissolves smoothly toward horizon floor)
    vfade = np.linspace(0.75, 0.08, ah, dtype=np.float32)[:, None]
    # Horizontal edge fade at far left/right of screen so curve fades cleanly into sky
    hfade = np.clip(np.minimum(xs / 90.0, (W - xs) / 90.0), 0.0, 1.0)
    hfade_full = np.interp(np.arange(W), xs, hfade).astype(np.float32)[None, :]

    al = (m_left.astype(np.float32) / 255.0) * vfade * hfade_full * 0.65
    ar = (m_right.astype(np.float32) / 255.0) * vfade * hfade_full * 0.45
    area_roi = area_roi * (1.0 - al[:, :, None]) + np.array(theme["area_past"], dtype=np.float32) * al[:, :, None]
    area_roi = area_roi * (1.0 - ar[:, :, None]) + np.array(theme["area_future"], dtype=np.float32) * ar[:, :, None]
    canvas_rgb[y_min_a:y_max_a, :] = np.clip(area_roi, 0, 255).astype(np.uint8)

    # 2. Glowing 2-tone curve strokes (Left = glowing gold, Right = soft lavender)
    line_past = np.zeros((ah, W, 3), dtype=np.uint8)
    line_fut = np.zeros((ah, W, 3), dtype=np.uint8)
    pl_pts = np.column_stack([xs[:mid_i + 1], ys[:mid_i + 1] - y_min_a]).astype(np.int32)
    pr_pts = np.column_stack([xs[mid_i:], ys[mid_i:] - y_min_a]).astype(np.int32)

    cv2.polylines(line_past, [pl_pts], False, tuple(int(c) for c in theme["track_past"]), 9, cv2.LINE_AA)
    cv2.polylines(line_fut, [pr_pts], False, tuple(int(c) for c in theme["track_future"]), 5, cv2.LINE_AA)

    # Fade stroke edges cleanly into left/right edges
    lp_f = line_past.astype(np.float32) * hfade_full[:, :, None]
    lf_f = line_fut.astype(np.float32) * hfade_full[:, :, None]

    # Golden bloom on past curve!
    bloom_past = cv2.GaussianBlur(lp_f, (0, 0), sigmaX=14, sigmaY=14)
    roi2 = canvas_rgb[y_min_a:y_max_a, :].astype(np.float32)
    if theme["is_dark"]:
        roi2 = np.clip(roi2 + bloom_past * 1.15, 0, 255)
    ap_m = np.clip(np.max(lp_f, axis=2) / 255.0, 0.0, 1.0)[:, :, None]
    af_m = np.clip(np.max(lf_f, axis=2) / 255.0, 0.0, 1.0)[:, :, None]
    roi2 = roi2 * (1.0 - af_m) + lf_f * af_m
    roi2 = roi2 * (1.0 - ap_m) + lp_f * ap_m
    canvas_rgb[y_min_a:y_max_a, :] = np.clip(roi2, 0, 255).astype(np.uint8)

    # 3. Floating phase labels riding along the terrain!
    pil_im = Image.fromarray(canvas_rgb)
    draw = ImageDraw.Draw(pil_im)
    # Check 3 neighboring cycles (-1, 0, +1) so labels scroll seamlessly across loop seams!
    cycle_base = math.floor(t / total_dur)
    for cyc in (cycle_base - 1, cycle_base, cycle_base + 1):
        for ph in phases:
            t_mid = cyc * total_dur + 0.5 * (ph["t0"] + ph["t1"])
            lx = cx + (t_mid - t) * px_per_sec
            if -120 < lx < W + 120:
                ly = y_bot - eval_level(t_mid) * (y_bot - y_top) - 96
                is_active = (cyc * total_dur + ph["t0"] <= t < cyc * total_dur + ph["t1"])
                col = theme["track_past"] if is_active else theme["track_future"]
                # Subtle edge opacity fade
                edge_f = min(1.0, max(0.0, min(lx, W - lx) / 110.0))
                if edge_f > 0.12:
                    lbl = ph.get("track_label", ph["type"])
                    bbox = draw.textbbox((0, 0), lbl, font=fonts["track_lbl"])
                    tw = bbox[2] - bbox[0]
                    # Blend color toward bg near edges
                    bg_ref = theme["bg_mid"]
                    fc = tuple(int(bg_ref[k] + (col[k] - bg_ref[k]) * edge_f) for k in range(3))
                    draw.text((lx - tw / 2, ly), lbl, font=fonts["track_lbl"], fill=fc)
    canvas_rgb[:] = np.array(pil_im)

    # 4. Luminous Glowing Center Orb (locked at x = 540, y = orb_y!)
    ox, oy = int(cx), int(round(orb_y))
    opad = 110
    ox0, oy0 = max(0, ox - opad), max(0, oy - opad)
    ox1, oy1 = min(W, ox + opad), min(H, oy + opad)
    oh, ow = oy1 - oy0, ox1 - ox0
    orb_roi = canvas_rgb[oy0:oy1, ox0:ox1].astype(np.float32)

    gy, gx = np.mgrid[0:oh, 0:ow].astype(np.float32)
    dist = np.hypot(gx - (ox - ox0), gy - (oy - oy0))
    # Soft wide golden halo
    halo = np.exp(-((dist / 54.0) ** 2)) * (0.92 if theme["is_dark"] else 0.45)
    halo2 = np.exp(-((dist / 28.0) ** 2)) * (0.65 if theme["is_dark"] else 0.35)
    gcol = np.array(theme["orb_glow"], dtype=np.float32)
    if theme["is_dark"]:
        orb_roi = np.clip(orb_roi + gcol * (halo + halo2)[:, :, None], 0, 255)
    else:
        orb_roi = orb_roi * (1.0 - halo[:, :, None] * 0.45) + gcol * (halo[:, :, None] * 0.45)
    canvas_rgb[oy0:oy1, ox0:ox1] = np.clip(orb_roi, 0, 255).astype(np.uint8)

    # Crisp white ring + warm golden core orb
    cv2.circle(canvas_rgb, (ox, oy), 28, tuple(int(c) for c in theme["orb_ring"]), -1, cv2.LINE_AA)
    cv2.circle(canvas_rgb, (ox, oy), 22, tuple(int(c) for c in theme["orb_core"]), -1, cv2.LINE_AA)
    # Tiny specular highlight inside orb
    cv2.circle(canvas_rgb, (ox - 6, oy - 6), 5, (255, 250, 220), -1, cv2.LINE_AA)


def draw_clock_dial(canvas_rgb, t, total_dur, phases, eval_level, theme, fonts):
    """Alternative 'Breathe with the clock' circular arc dial surrounding the central lungs."""
    cx, cy, r = W // 2, 1020, 385
    # Color-coded circular segments for inhale / hold / exhale
    seg_cols = {
        "inhale": theme["track_past"],
        "hold": theme["lung_fill_top"],
        "exhale": theme["track_future"],
    }
    for ph in phases:
        a0 = -90.0 + (ph["t0"] / total_dur) * 360.0
        a1 = -90.0 + (ph["t1"] / total_dur) * 360.0
        col = tuple(int(c) for c in seg_cols.get(ph["type"], theme["track_future"]))
        cv2.ellipse(canvas_rgb, (cx, cy), (r, r), 0, a0, a1, col, 22, cv2.LINE_AA)

    cv2.circle(canvas_rgb, (cx, cy), r + 15, tuple(int(c) for c in theme["lung_outline"]), 4, cv2.LINE_AA)
    cv2.circle(canvas_rgb, (cx, cy), r - 15, tuple(int(c) for c in theme["lung_outline"]), 3, cv2.LINE_AA)

    # Moving orb around dial perimeter
    ang = math.radians(-90.0 + ((t % total_dur) / total_dur) * 360.0)
    ox, oy = int(round(cx + r * math.cos(ang))), int(round(cy + r * math.sin(ang)))
    cv2.circle(canvas_rgb, (ox, oy), 26, tuple(int(c) for c in theme["orb_ring"]), -1, cv2.LINE_AA)
    cv2.circle(canvas_rgb, (ox, oy), 19, tuple(int(c) for c in theme["orb_core"]), -1, cv2.LINE_AA)


def render_breath_frame(t, config, base_bg, stars, fonts, compiled_proto):
    """Renders 1 silky 1080x1920 anti-aliased guided breathing frame at time t."""
    total_dur, phases, get_phase, eval_level = compiled_proto
    theme = THEMES.get(config.get("theme", "midnight_starry"), THEMES["midnight_starry"])
    layout = config.get("layout", "scrolling_terrain")

    frame = base_bg.copy()
    t_norm = (t % total_dur) / total_dur

    # 1. Gently twinkling starfield (for dark night themes)
    if theme["stars"]:
        for (sx, sy, sr, sph, sfreq) in stars:
            twinkle = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(t_norm * 2.0 * math.pi * sfreq + sph))
            bri = int(round(255 * twinkle))
            col = (bri, bri, min(255, int(bri * 1.06)))
            cv2.circle(frame, (int(sx), int(sy)), max(1, int(round(sr))), col, -1, cv2.LINE_AA)

    fill_level = eval_level(t)
    ph, ph_u, _ = get_phase(t)

    # 2. Primary visualizer geometry
    if layout == "clock_dial":
        draw_glowing_lungs(frame, W // 2, 1045, 225, fill_level, t_norm, theme, dash_levels=())
        draw_clock_dial(frame, t, total_dur, phases, eval_level, theme, fonts)
    else:
        draw_scrolling_terrain(frame, t, total_dur, phases, eval_level, theme, fonts)
        dashes = tuple(config.get("lung_dashes", [0.33, 0.67]))
        draw_glowing_lungs(frame, W // 2, 1340, 268, fill_level, t_norm, theme, dash_levels=dashes)

    # 3. Editorial Typography (Top Title + Bottom Live Phase Prompt & Gentle Counter)
    pil_im = Image.fromarray(frame)
    draw = ImageDraw.Draw(pil_im)

    # Top Title & Subtitle
    title = config["title"]
    subtitle = config["subtitle"]
    tb = draw.textbbox((0, 0), title, font=fonts["title"])
    draw.text(((W - (tb[2] - tb[0])) / 2, 220), title, font=fonts["title"], fill=theme["title"])
    sb = draw.textbbox((0, 0), subtitle, font=fonts["subtitle"])
    draw.text(((W - (sb[2] - sb[0])) / 2, 322), subtitle, font=fonts["subtitle"], fill=theme["subtitle"])

    # Bottom Live Phase Instruction (smooth crossfade at edges of phase!)
    prompt_txt = ph["prompt"]
    sub_txt = ph.get("subprompt", "")
    p_col_key = "prompt_inhale" if ph["type"] == "inhale" else ("prompt_hold" if ph["type"] == "hold" else "prompt_exhale")
    p_col = theme[p_col_key]

    # Subtle 1..N second counter inside current phase (e.g. "4" -> "1 · 2 · 3 · 4")
    sec_in_phase = min(int(math.floor(ph_u * ph["dur"])) + 1, max(1, int(round(ph["dur"]))))
    if config.get("show_counter", True):
        prompt_display = f"{prompt_txt}  ·  {sec_in_phase}"
    else:
        prompt_display = prompt_txt

    pb = draw.textbbox((0, 0), prompt_display, font=fonts["prompt"])
    draw.text(((W - (pb[2] - pb[0])) / 2, 1630), prompt_display, font=fonts["prompt"], fill=p_col)
    if sub_txt:
        sb2 = draw.textbbox((0, 0), sub_txt, font=fonts["subprompt"])
        draw.text(((W - (sb2[2] - sb2[0])) / 2, 1718), sub_txt, font=fonts["subprompt"], fill=theme["subprompt"])

    # Optional subtle creator watermark
    wm = config.get("watermark", "")
    if wm:
        draw.text((195, 1590), wm, font=fonts["watermark"], fill=theme["watermark"])

    return np.array(pil_im)
