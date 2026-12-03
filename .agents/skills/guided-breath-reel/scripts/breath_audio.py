import math
import wave
import numpy as np
from scipy.signal import butter, lfilter, fftconvolve
from breath_engine import compile_breath_protocol

SR = 44100


def bandpass(sig, low, high, sr=SR, order=2):
    nyq = 0.5 * sr
    b, a = butter(order, [max(20.0, low) / nyq, min(nyq * 0.94, high) / nyq], btype="band")
    return lfilter(b, a, sig)


def lowpass(sig, cutoff, sr=SR, order=2):
    nyq = 0.5 * sr
    b, a = butter(order, min(nyq * 0.94, cutoff) / nyq, btype="low")
    return lfilter(b, a, sig)


def make_pink_noise(n, rng):
    """Voss-McCartney / FFT 1/f pink noise for silky organic air breath (zero harsh white-noise hiss)."""
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    scale = 1.0 / np.maximum(freqs, 20.0) ** 0.52
    pink = np.fft.irfft(spec * scale, n=n)
    return pink / (np.std(pink) + 1e-9)


def circular_reverb(sig_l, sig_r, rt60=2.4, wet=0.42, seed=42):
    """
    Circular FFT stereo spa/cathedral hall reverb — wraps the decay tail smoothly from end -> start
    so looping the breathing video 5-10 rounds has ZERO audible seam!
    """
    rng = np.random.default_rng(seed)
    n_ir = int(rt60 * SR)
    t_ir = np.arange(n_ir, dtype=np.float64) / SR
    env = np.exp(-6.9 * t_ir / rt60)
    pre = int(0.022 * SR)
    ir_l = rng.standard_normal(n_ir) * env
    ir_r = rng.standard_normal(n_ir) * env
    ir_l[:pre] = 0.0
    ir_r[:pre] = 0.0
    ir_l = bandpass(ir_l, 120.0, 3200.0, order=2)
    ir_r = bandpass(ir_r, 120.0, 3200.0, order=2)
    norm = np.sqrt(np.mean(ir_l ** 2) + np.mean(ir_r ** 2)) + 1e-12
    ir_l = (ir_l / norm) * 0.030
    ir_r = (ir_r / norm) * 0.030

    n = len(sig_l)
    wl_full = fftconvolve(sig_l, ir_l, mode="full")
    wr_full = fftconvolve(sig_r, ir_r, mode="full")

    # Circularly wrap reverb tail past n back onto the beginning of the loop!
    wl = wl_full[:n].copy()
    wr = wr_full[:n].copy()
    tail_len = min(n, len(wl_full) - n)
    if tail_len > 0:
        wl[:tail_len] += wl_full[n:n + tail_len]
        wr[:tail_len] += wr_full[n:n + tail_len]
    return sig_l + wl * wet, sig_r + wr * wet


def add_singing_bowl(buf_l, buf_r, t_start, freq, dur, amp=0.28, pan=0.0):
    """
    Warm Himalayan crystal singing bowl note with authentic gentle meditative beating overtones.
    Wraps seamlessly modulo len(buf_l) for click-free infinite looping!
    """
    n_tot = len(buf_l)
    idx0 = int(round(t_start * SR)) % n_tot
    n_note = int(dur * SR)
    t = np.arange(n_note, dtype=np.float64) / SR

    # Soft mallet attack (45ms) + lush exponential singing decay
    env = (1.0 - np.exp(-t / 0.045)) * np.exp(-t / (dur * 0.42))
    # Authentic bowl harmonics: fundamental + subtle beating doublet + glassy 2.756x partial
    sig = (
        0.58 * np.sin(2.0 * np.pi * freq * t)
        + 0.28 * np.sin(2.0 * np.pi * (freq * 1.0028) * t + 0.4)
        + 0.11 * np.sin(2.0 * np.pi * (freq * 2.0) * t) * np.exp(-t / (dur * 0.22))
        + 0.05 * np.sin(2.0 * np.pi * (freq * 2.756) * t) * np.exp(-t / (dur * 0.14))
    ) * env * amp

    gl = math.cos((pan + 1.0) * 0.25 * math.pi)
    gr = math.sin((pan + 1.0) * 0.25 * math.pi)
    # Circular wrap write
    end1 = min(n_note, n_tot - idx0)
    buf_l[idx0:idx0 + end1] += sig[:end1] * gl
    buf_r[idx0:idx0 + end1] += sig[:end1] * gr
    if end1 < n_note:
        rem = n_note - end1
        buf_l[:rem] += sig[end1:end1 + rem] * gl
        buf_r[:rem] += sig[end1:end1 + rem] * gr


def synthesize_breath_audio(config, out_wav_path):
    """
    Synthesizes soothing, seamlessly loopable 44.1 kHz stereo breathwork audio:
      1. Warm floating C-major 9th ambient pad drone (exact integer-cycle periodic loop!)
      2. Crystal singing bowl chimes marking each breath phase transition (inhale / sip / hold / exhale)
      3. Ultra-soft organic pink-noise nasal inhale & warm sighing exhale breath foley
      4. Circular stereo spa reverb + gentle nighttime mastering (-19.0 dBFS RMS)
    """
    total_dur, phases, _, _ = compile_breath_protocol(config)
    n = int(round(total_dur * SR))
    t_arr = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(config.get("audio_seed", 432))

    mix_l = np.zeros(n, dtype=np.float64)
    mix_r = np.zeros(n, dtype=np.float64)

    # 1. Seamless Periodic Warm Ambient Pad (snap frequencies to exact integer cycles over total_dur!)
    # C3 (130.8), G3 (196.0), D4 (293.7), E4 (329.6)
    def snap_loop_freq(f_hz):
        cycles = max(1, int(round(f_hz * total_dur)))
        return cycles / total_dur

    pad_notes = [
        (snap_loop_freq(130.81), 0.26, -0.15),
        (snap_loop_freq(196.00), 0.20, +0.18),
        (snap_loop_freq(261.63), 0.14, -0.22),
        (snap_loop_freq(329.63), 0.10, +0.25),
    ]
    # Gentle slow breathing swell on pad (1 full cycle over total_dur!)
    pad_lfo = 0.78 + 0.22 * np.sin(2.0 * np.pi * t_arr / total_dur - 0.5)
    for pf, pa, pan in pad_notes:
        w = np.sin(2.0 * np.pi * pf * t_arr) * pa * pad_lfo
        gl = math.cos((pan + 1.0) * 0.25 * math.pi)
        gr = math.sin((pan + 1.0) * 0.25 * math.pi)
        mix_l += w * gl
        mix_r += w * gr

    # 2. Crystal Singing Bowl Phase Chimes (C4 -> E4 -> G4 -> B4 -> C4 soothing harmonic arc)
    inhale_notes = [261.63, 329.63, 392.00]  # C4, E4, G4
    for ph in phases:
        t0, dur, ptype = ph["t0"], ph["dur"], ph["type"]
        if ptype == "inhale" and ph.get("curve") == "sip_steps":
            steps = int(ph.get("steps", 3))
            for k in range(steps):
                tk = t0 + (k / steps) * dur
                add_singing_bowl(mix_l, mix_r, tk, inhale_notes[k % len(inhale_notes)], 2.6, amp=0.22, pan=-0.2 + 0.2 * k)
        elif ptype == "inhale":
            add_singing_bowl(mix_l, mix_r, t0, 261.63, min(dur + 2.5, 6.0), amp=0.26, pan=-0.20)
            add_singing_bowl(mix_l, mix_r, t0 + dur * 0.45, 329.63, min(dur + 2.5, 6.0), amp=0.18, pan=+0.22)
        elif ptype == "hold":
            # Soft glowing celestial fifth & major-7th shimmer during hold!
            add_singing_bowl(mix_l, mix_r, t0, 392.00, min(dur + 2.5, 8.0), amp=0.24, pan=+0.15)
            add_singing_bowl(mix_l, mix_r, t0 + dur * 0.35, 493.88, min(dur + 2.0, 6.5), amp=0.13, pan=-0.25)
        elif ptype == "exhale":
            # Deep comforting downward resolution back home to C3 + E4 -> C4
            add_singing_bowl(mix_l, mix_r, t0, 329.63, min(dur + 1.8, 7.5), amp=0.22, pan=0.0)
            add_singing_bowl(mix_l, mix_r, t0 + dur * 0.38, 261.63, min(dur + 1.5, 6.5), amp=0.24, pan=-0.12)

    # 3. Ultra-Soft Organic Nasal Inhale & Warm Sighing Exhale Breath Foley
    pink = make_pink_noise(n, rng)
    inhale_air = bandpass(pink, 650.0, 2100.0, order=2)
    exhale_air = bandpass(pink, 320.0, 1350.0, order=2)
    breath_bus = np.zeros(n, dtype=np.float64)

    for ph in phases:
        i0 = int(round(ph["t0"] * SR))
        i1 = min(n, int(round(ph["t1"] * SR)))
        seg_n = i1 - i0
        if seg_n < 128:
            continue
        u = np.linspace(0.0, 1.0, seg_n)
        if ph["type"] == "inhale":
            if ph.get("curve") == "sip_steps":
                steps = int(ph.get("steps", 3))
                env = np.zeros(seg_n)
                step_n = seg_n // steps
                for k in range(steps):
                    s0, s1 = k * step_n, min(seg_n, (k + 1) * step_n)
                    su = np.linspace(0.0, 1.0, s1 - s0)
                    # Crisp gentle nasal sniff pulse in first 62% of each step
                    env[s0:s1] = np.where(su < 0.65, np.sin(np.pi * su / 0.65) ** 1.3, 0.0)
                breath_bus[i0:i1] += inhale_air[i0:i1] * env * 0.24
            else:
                # Smooth gentle nasal inhale swell
                env = (np.sin(np.pi * u) ** 1.15) * (0.65 + 0.35 * u)
                breath_bus[i0:i1] += inhale_air[i0:i1] * env * 0.20
        elif ph["type"] == "exhale":
            # Soft long sighing exhale (gentle fade-in 12%, long serene release)
            env = np.minimum(1.0, u / 0.12) * ((1.0 - u) ** 0.65)
            breath_bus[i0:i1] += exhale_air[i0:i1] * env * 0.24

    mix_l += breath_bus * 0.95
    mix_r += np.roll(breath_bus, 11) * 0.95

    # 4. Circular Stereo Spa Reverb (100% seamless loop wrap!)
    wet_l, wet_r = circular_reverb(mix_l, mix_r, rt60=2.6, wet=0.48)
    stereo = np.stack([wet_l, wet_r], axis=1)

    # Gentle warm high-shelf rolloff so nighttime playback never sounds harsh
    stereo[:, 0] = lowpass(stereo[:, 0], 5500.0, order=2)
    stereo[:, 1] = lowpass(stereo[:, 1], 5500.0, order=2)

    # Normalize to soothing nighttime loudness (-19.0 dBFS RMS, matching Carolin's -19.9 dBFS!)
    rms_cur = np.sqrt(np.mean(stereo ** 2)) + 1e-12
    target_db = float(config.get("target_rms_db", -19.0))
    stereo *= (10.0 ** (target_db / 20.0)) / rms_cur
    stereo = np.tanh(stereo * 1.05) * 0.96

    final_rms = 20.0 * math.log10(float(np.sqrt(np.mean(stereo ** 2))) + 1e-12)
    final_peak = 20.0 * math.log10(float(np.max(np.abs(stereo))) + 1e-12)

    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(out_wav_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    return {"duration": total_dur, "rms_db": final_rms, "peak_db": final_peak}
