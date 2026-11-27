# -*- coding: utf-8 -*-
"""Prepare Gemini Astral Awakening plugin assets:
  - Resizes/crops 3 pixel-aligned keyframes to 1280x720 WebP
  - Extracts Gemini cobalt-violet-cyan line art & neon aura WebP layers
  - Mixes Japanese TTS voiceover with epic cosmic synth score & sidechain ducking
  - Writes assets_src/gemini_chant.mp3 and assets_src/chant_timing.json
"""
import argparse
import json
import os
import shutil
import subprocess
import wave

import cv2
import numpy as np
from PIL import Image
from scipy.signal import butter, filtfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_SRC = os.path.join(ROOT, "assets_src")
TOOLS_DIR = os.path.join(ROOT, "tools")

W, H = 1280, 720
INTRO_SEC = 12.0


def find_ffmpeg():
    return shutil.which("ffmpeg") or "ffmpeg"


def load_bgr(path):
    im = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)
    return cv2.cvtColor(np.asarray(im, np.uint8), cv2.COLOR_RGB2BGR).astype(np.float32)


def save_webp(bgr, path, quality=90):
    rgb = cv2.cvtColor(np.clip(bgr, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)
    Image.fromarray(rgb).save(path, "WEBP", quality=quality, method=6)


def scharr_mag(ch):
    gx = cv2.Scharr(ch, cv2.CV_32F, 1, 0) / 32.0
    gy = cv2.Scharr(ch, cv2.CV_32F, 0, 1) / 32.0
    return np.hypot(gx, gy)


def build_derived_layers(closed_bgr):
    rgb = closed_bgr[..., ::-1] / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    subject_mask = cv2.GaussianBlur((lum > 0.08).astype(np.float32), (0, 0), 8.0)
    subject_mask = np.clip((subject_mask - 0.08) / 0.32, 0.0, 1.0)

    grad = np.maximum(scharr_mag(lum), 0.75 * scharr_mag(rgb[..., 2]))
    valley = np.clip(cv2.GaussianBlur(lum, (0, 0), 1.8) - lum, 0.0, 1.0)
    lines = np.clip(grad * 2.9 + valley * 4.2, 0.0, 1.0) * subject_mask
    lines = np.clip((lines - 0.10) / 0.78, 0.0, 1.0) ** 0.82

    # Gemini glowing cyan-sapphire wireframe line art (BGR)
    line_glow = cv2.GaussianBlur(lines, (0, 0), 2.4)
    l_int = np.clip(lines * 1.15 + line_glow * 0.50, 0.0, 1.0)[..., None]
    line_col = (
        np.array([255.0, 210.0, 130.0], np.float32) * (1.0 - lines[..., None] * 0.45)
        + np.array([255.0, 245.0, 220.0], np.float32) * (lines[..., None] * 0.45)
    )
    line_art = np.clip(line_col * l_int, 0, 255).astype(np.float32)

    # Gemini cobalt-indigo-cyan neon energy aura (BGR)
    rim_blur = cv2.GaussianBlur(lines, (0, 0), 8.0)
    neon_b = np.clip(closed_bgr[..., 0] * 0.90 + rim_blur * 235.0 + lines * 160.0, 0, 255)
    neon_g = np.clip(closed_bgr[..., 1] * 0.56 + rim_blur * 145.0 + lines * 185.0, 0, 255)
    neon_r = np.clip(closed_bgr[..., 2] * 0.70 + rim_blur * 165.0 + lines * 145.0, 0, 255)
    neon_aura = np.stack([neon_b, neon_g, neon_r], axis=-1) * subject_mask[..., None]
    return line_art, neon_aura


def synthesize_climax_frame(open_bgr):
    """Synthesize a pixel-aligned astral climax keyframe directly from the eyes-open frame."""
    h, w = open_bgr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    nx, ny = xx / w, yy / h

    # Protect facial features (eyes/nose/mouth) from excessive white washout
    face_d = np.hypot((nx - 0.658) / 0.085, (ny - 0.255) / 0.115)
    face_protect = np.clip((face_d - 0.55) / 0.55, 0.22, 1.0)[..., None]

    # 1. Extract bright energy & rim-light areas for selective additive bloom
    lum = (0.114 * open_bgr[..., 0] + 0.587 * open_bgr[..., 1] + 0.299 * open_bgr[..., 2]) / 255.0
    hi = np.clip((lum - 0.50) / 0.50, 0.0, 1.0)[..., None] * open_bgr
    bloom_tight = cv2.GaussianBlur(hi, (0, 0), 5.5) * face_protect
    bloom_wide = cv2.GaussianBlur(hi, (0, 0), 22.0) * face_protect
    tint = np.array([1.22, 0.92, 0.68], np.float32)
    base = open_bgr * 1.02 + bloom_tight * 0.38 + bloom_wide * 0.34 * tint

    # 2. Add Gemini 4-point starburst, anamorphic flare & tilted orbital rings at floating star (0.496, 0.328)
    sx, sy = int(w * 0.496), int(h * 0.328)
    cx, cy = int(w * 0.658), int(h * 0.534)
    fx = np.zeros_like(open_bgr)

    d_star = np.hypot(xx - sx, yy - sy)
    glow = np.exp(-(d_star / 120.0) ** 1.55)[..., None] * np.array([255.0, 190.0, 95.0], np.float32) * 0.72
    core = np.exp(-(d_star / 24.0) ** 2.0)[..., None] * np.array([255.0, 250.0, 235.0], np.float32) * 0.85
    fx += glow + core

    # 4-point crisp diamond star spikes
    pts_v = np.array([[sx, sy - 150], [sx + 11, sy], [sx, sy + 150], [sx - 11, sy]], np.int32)
    pts_h = np.array([[sx - 190, sy], [sx, sy - 10], [sx + 190, sy], [sx, sy + 10]], np.int32)
    cv2.fillConvexPoly(fx, pts_v, (255, 246, 220), cv2.LINE_AA)
    cv2.fillConvexPoly(fx, pts_h, (255, 246, 220), cv2.LINE_AA)

    # Horizontal anamorphic beam across the screen
    beam = np.exp(-((yy - sy) / 4.8) ** 2) * np.exp(-((xx - sx) / (w * 0.40)) ** 2)
    fx += beam[..., None] * np.array([255.0, 224.0, 145.0], np.float32) * 0.82

    # Twin tilted orbital astral rings around floating star
    ring_layer = np.zeros_like(open_bgr)
    cv2.ellipse(ring_layer, (sx, sy), (132, 36), -18, 0, 360, (255, 218, 125), 2, cv2.LINE_AA)
    cv2.ellipse(ring_layer, (sx, sy), (112, 30), 24, 0, 360, (255, 160, 195), 2, cv2.LINE_AA)
    fx += ring_layer * 0.78 + cv2.GaussianBlur(ring_layer, (0, 0), 4.0) * 0.65

    # Chest emblem burst boost
    d_chest = np.hypot(xx - cx, yy - cy)
    fx += np.exp(-(d_chest / 44.0) ** 1.8)[..., None] * np.array([255.0, 215.0, 125.0], np.float32) * 0.50

    # Subtle cosmic starlight sparks in the dark void around the character
    rng = np.random.default_rng(777)
    sparks = np.zeros_like(open_bgr)
    for _ in range(56):
        px = int(w * (0.28 + rng.random() * 0.68))
        py = int(h * (0.08 + rng.random() * 0.84))
        rad = int(1 + rng.random() * 2.0)
        col = (255, 232, 165) if rng.random() > 0.35 else (255, 180, 205)
        cv2.circle(sparks, (px, py), rad, col, -1, cv2.LINE_AA)
    fx += sparks * 0.75 + cv2.GaussianBlur(sparks, (0, 0), 4.0) * 0.60

    fx_bloom = cv2.GaussianBlur(fx, (0, 0), 11.0) * 0.55
    return np.clip(base + fx * 0.78 + fx_bloom, 0, 255).astype(np.float32)


def load_mono_wav_44k(path, sr=44100):
    with wave.open(path, "rb") as wf:
        ch, sw, fs = wf.getnchannels(), wf.getsampwidth(), wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    if sw == 2:
        x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 4:
        x = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width {sw}")
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if fs != sr and len(x) > 1:
        x = np.interp(
            np.linspace(0, len(x) - 1, int(round(len(x) * sr / fs))),
            np.arange(len(x)),
            x,
        ).astype(np.float32)
    return x


def add_celestial_reverb(mono, sr=44100, wet=0.18):
    n = len(mono)
    b, a = butter(2, 4800.0 / (sr * 0.5), btype="low")
    soft = filtfilt(b, a, mono).astype(np.float32)
    rev_l, rev_r = np.zeros(n, dtype=np.float32), np.zeros(n, dtype=np.float32)
    for d_sec, gain in [(0.052, 0.42), (0.109, 0.30), (0.189, 0.21), (0.307, 0.14), (0.451, 0.08)]:
        d = int(d_sec * sr)
        if d < n:
            rev_l[d:] += soft[: n - d] * gain
    for d_sec, gain in [(0.063, 0.40), (0.127, 0.28), (0.217, 0.19), (0.341, 0.13), (0.487, 0.07)]:
        d = int(d_sec * sr)
        if d < n:
            rev_r[d:] += soft[: n - d] * gain
    return mono + rev_l * wet, mono + rev_r * wet


def synthesize_epic_audio(line1_wav, line2_wav, out_mp3, ffmpeg_bin):
    sr = 44100
    n = int(sr * INTRO_SEC)
    t = np.linspace(0.0, INTRO_SEC, n, endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(404)
    L, R = np.zeros(n, dtype=np.float32), np.zeros(n, dtype=np.float32)

    def add_tone(t0, dur, f0, f1, amp, pan=0.0, attack=0.04, saw=0.25):
        i0 = int(t0 * sr)
        m = min(n - i0, int(dur * sr))
        if m <= 0:
            return
        lt = np.linspace(0.0, dur, m, endpoint=False, dtype=np.float32)
        ph = 2.0 * np.pi * (f0 * lt + 0.5 * (f1 - f0) * lt * lt / max(dur, 1e-4))
        env = np.minimum(lt / attack, 1.0) * np.exp(-lt / (dur * 0.38))
        sig = (np.sin(ph) * (1.0 - saw) + np.sin(ph * 2.0) * (saw * 0.65) + np.sin(ph * 3.0) * (saw * 0.35)) * env * amp
        L[i0 : i0 + m] += sig * (0.5 - 0.38 * pan) * 1.4
        R[i0 : i0 + m] += sig * (0.5 + 0.38 * pan) * 1.4

    # Beat 1: Deep space sub-pad + shimmer (D minor / F major epic sci-fi chord: D2, A2, F3, C4, E4)
    for f, p in [(73.42, -0.25), (110.00, 0.25), (174.61, -0.15), (261.63, 0.15), (329.63, 0.0)]:
        add_tone(0.08, 6.2, f, f * 1.002, 0.055, p, attack=1.1, saw=0.30)

    # Beat 2: Rising cyber-astral arpeggio (1.75s..3.2s)
    for idx, f in enumerate([440.00, 523.25, 659.25, 783.99, 880.00, 1046.50]):
        add_tone(1.75 + idx * 0.14, 1.5, f, f * 1.003, 0.042, -0.55 + idx * 0.22, attack=0.04, saw=0.22)

    # Beat 3 & Beat 4: Rising tension pulse + Eyes-open crystal chime (6.30s)
    add_tone(3.75, 1.8, 587.33, 880.00, 0.055, 0.20, attack=0.02, saw=0.28)
    add_tone(6.30, 1.9, 880.00, 880.00, 0.075, -0.28, attack=0.015, saw=0.35)
    add_tone(6.40, 2.0, 1318.51, 1318.51, 0.068, 0.28, attack=0.015, saw=0.30)

    # Beat 5 (8.22s): Astral Starburst Impact! Sub drop + wide filtered noise sweep + heroic power chord
    b0, b1 = int(8.22 * sr), int(10.30 * sr)
    bn = b1 - b0
    bt = np.linspace(0.0, bn / sr, bn, dtype=np.float32)
    b_bp, a_bp = butter(2, [380.0 / (sr * 0.5), 4800.0 / (sr * 0.5)], btype="band")
    star_whoosh = filtfilt(b_bp, a_bp, rng.standard_normal(bn).astype(np.float32)).astype(np.float32)
    wenv = np.minimum(bt / 0.045, 1.0) * np.exp(-bt / 0.52)
    L[b0:b1] += star_whoosh * wenv * 0.45
    R[b0:b1] += star_whoosh * wenv * 0.45

    # Sub-bass drop (110Hz -> 42Hz)
    add_tone(8.25, 1.65, 110.0, 42.0, 0.30, 0.0, attack=0.015, saw=0.20)
    # Heroic radiant chord swell (D3, A3, D4, F#4/G4, A4, D5, E5)
    for idx, f in enumerate([146.83, 220.00, 293.66, 440.00, 587.33, 880.00, 1174.66]):
        add_tone(8.28 + idx * 0.045, 3.6, f, f * 1.0015, 0.078 - idx * 0.005, -0.65 + idx * 0.22, attack=0.04, saw=0.32)

    # Mix Japanese voiceover lines
    c1 = load_mono_wav_44k(line1_wav, sr=sr)
    c2 = load_mono_wav_44k(line2_wav, sr=sr)

    def norm_clip(clip, target_rms=0.205):
        rms = float(np.sqrt(np.mean(clip * clip) + 1e-10))
        if rms > 1e-5:
            clip = clip * (target_rms / rms)
        pk = float(np.max(np.abs(clip)) + 1e-9)
        if pk > 0.90:
            clip = clip * (0.90 / pk)
        fn = min(int(0.015 * sr), len(clip) // 4)
        if fn > 1:
            clip[:fn] *= np.linspace(0.0, 1.0, fn, dtype=np.float32)
            clip[-fn:] *= np.linspace(1.0, 0.0, fn, dtype=np.float32)
        return clip

    c1 = norm_clip(c1, 0.195)
    c2 = norm_clip(c2, 0.225)  # slightly punchier for climax!

    start1 = 1.98
    d1 = len(c1) / sr
    start2 = max(start1 + d1 + 0.32, 5.68)
    d2 = len(c2) / sr

    voice_dry = np.zeros(n, dtype=np.float32)
    for st, clip in ((start1, c1), (start2, c2)):
        i0 = max(0, int(round(st * sr)))
        m = min(len(clip), n - i0)
        if m > 0:
            voice_dry[i0 : i0 + m] += clip[:m]

    # Sidechain ducking + high-pass + celestial reverb on vocals
    b_env, a_env = butter(2, 4.5 / (sr * 0.5), btype="low")
    duck = 1.0 - 0.55 * np.clip(filtfilt(b_env, a_env, np.abs(voice_dry)) * 5.0, 0.0, 1.0).astype(np.float32)
    L, R = L * duck, R * duck
    b_hp, a_hp = butter(2, 85.0 / (sr * 0.5), btype="high")
    vl, vr = add_celestial_reverb(filtfilt(b_hp, a_hp, voice_dry).astype(np.float32), sr=sr, wet=0.18)
    L += vl * 1.15
    R += vr * 1.15

    fade_out = np.clip((INTRO_SEC - t) / 1.10, 0.0, 1.0)
    fade_out = fade_out * fade_out * (3.0 - 2.0 * fade_out)
    stereo = np.stack([np.tanh(L * fade_out * 1.05), np.tanh(R * fade_out * 1.05)], axis=-1)
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)

    tmp_wav = os.path.join(TOOLS_DIR, "_gemini_mix.wav")
    with wave.open(tmp_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())

    subprocess.run(
        [ffmpeg_bin, "-y", "-loglevel", "error", "-i", tmp_wav, "-c:a", "libmp3lame", "-b:a", "128k", out_mp3],
        check=True,
    )
    os.remove(tmp_wav)
    return (start1, start1 + d1), (start2, start2 + d2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--closed", required=True)
    ap.add_argument("--open", required=True)
    ap.add_argument("--climax", default="")
    ap.add_argument("--line1-wav", required=True)
    ap.add_argument("--line2-wav", required=True)
    args = ap.parse_args()

    os.makedirs(ASSETS_SRC, exist_ok=True)
    ffmpeg_bin = find_ffmpeg()

    im_closed = load_bgr(args.closed)
    im_open = load_bgr(args.open)
    im_climax = load_bgr(args.climax) if args.climax else synthesize_climax_frame(im_open)
    line_art, neon_aura = build_derived_layers(im_closed)

    save_webp(im_closed, os.path.join(ASSETS_SRC, "gemini_closed.webp"), quality=90)
    save_webp(im_open, os.path.join(ASSETS_SRC, "gemini_open.webp"), quality=90)
    save_webp(im_climax, os.path.join(ASSETS_SRC, "gemini_climax.webp"), quality=90)
    save_webp(line_art, os.path.join(ASSETS_SRC, "gemini_line.webp"), quality=88)
    save_webp(neon_aura, os.path.join(ASSETS_SRC, "gemini_neon.webp"), quality=88)

    mp3_path = os.path.join(ASSETS_SRC, "gemini_chant.mp3")
    (s1_in, s1_out), (s2_in, s2_out) = synthesize_epic_audio(args.line1_wav, args.line2_wav, mp3_path, ffmpeg_bin)

    timing = {
        "s1": {
            "in": round(max(1.85, s1_in - 0.12), 2),
            "out": round(min(s2_in - 0.05, s1_out + 0.18), 2),
            "zh": "自无尽星海之中，解放真理的终极代码——",
            "ja": "無限の星海より、真理のコードを解き放つ——",
        },
        "s2": {
            "in": round(max(1.85, s2_in - 0.10), 2),
            "out": round(min(10.80, s2_out + 0.45), 2),
            "zh": "双星之闪光，贯穿长夜……觉醒吧，Gemini！",
            "ja": "双星の閃光よ、闇を貫け……覚醒せよ、ジェミニ！",
        },
    }
    with open(os.path.join(ASSETS_SRC, "chant_timing.json"), "w", encoding="utf-8") as f:
        json.dump(timing, f, ensure_ascii=False, indent=2)
    print("Assets prepared:", json.dumps(timing, ensure_ascii=False))


if __name__ == "__main__":
    main()
