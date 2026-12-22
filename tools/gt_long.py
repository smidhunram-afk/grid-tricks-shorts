"""Horizontal (1920x1080) helpers for Grid Tricks long videos (weekly problem-solving videos).
Reuses the drawing and audio code from gt_engine.py without changing it, so the Shorts are unaffected."""
import math, subprocess
import cairocffi as cairo
from gt_engine import (BG, WHITE, MUTED, RED, TEAL, BLUE, GREEN, YELLOW, GRID, HEAD, INK, GHOST, FPS,
                       TE, clamp, ease, pop, font, text, rrect, make_audio, mux)
from gt_sheet import sheet, typed, GOOD, DRED, SELB, RH, RN

LW, LH = 1920, 1080


def fade(t, s, e, f=0.3):
    return ease((t - s) / f) * (1 - ease((t - (e - f)) / f))


def head(ctx, t, step, label, start, color=TEAL):
    """Top-left heading with an optional coloured step badge."""
    a = ease((t - start) / 0.4)
    x = 80
    if step:
        font(ctx, 32)
        w = TE(ctx, step).x_advance + 48
        ctx.set_source_rgba(*color, a)
        rrect(ctx, x, 62, w, 60, 30)
        ctx.fill()
        text(ctx, step, x + w / 2, 103, 32, BG, alpha=a)
        x += w + 26
    text(ctx, label, x, 112, 56, WHITE, align="left", alpha=a)


def cap(ctx, t, s, start, end, color=WHITE):
    """Bottom caption (the video has no voice, so captions carry the explanation)."""
    if not (start <= t < end):
        return
    a = fade(t, start, end, 0.25)
    font(ctx, 42)
    bw = TE(ctx, s).x_advance + 64
    ctx.set_source_rgba(0, 0, 0, 0.6 * a)
    rrect(ctx, LW / 2 - bw / 2, 966, bw, 80, 20)
    ctx.fill()
    text(ctx, s, LW / 2, 1020, 42, color, alpha=a)


def card(ctx, x, y, w, h, a=1.0, tint=(1, 1, 1), op=0.07):
    ctx.set_source_rgba(*tint, op * a)
    rrect(ctx, x, y, w, h, 22)
    ctx.fill()


def keys(ctx, t, ks, start, cx, cy, size=44):
    """Animated keycaps centred on cx."""
    a = ease((t - start) / 0.3)
    if a <= 0:
        return
    press = clamp((t - start - 0.35) / 0.15) * (1 - clamp((t - start - 0.6) / 0.2))
    font(ctx, size)
    ws = [max(104, TE(ctx, k).x_advance + 52) for k in ks]
    gap, kh = 64, int(size * 2)
    x = cx - (sum(ws) + gap * (len(ks) - 1)) / 2
    for i, (k, w) in enumerate(zip(ks, ws)):
        dy = 7 * press
        ctx.set_source_rgba(0.02, 0.03, 0.06, a)
        rrect(ctx, x, cy + 10, w, kh, 14)
        ctx.fill()
        ctx.set_source_rgba(0.93, 0.95, 0.98, a)
        rrect(ctx, x, cy + dy, w, kh, 14)
        ctx.fill()
        text(ctx, k, x + w / 2, cy + dy + kh * 0.66, size, INK, alpha=a)
        if i < len(ks) - 1:
            text(ctx, "+", x + w + gap / 2, cy + kh * 0.68, size, WHITE, alpha=a)
        x += w + gap


def fxbar(ctx, x, y, w, segs, a=1.0):
    ctx.set_source_rgba(1, 1, 1, a)
    rrect(ctx, x, y, w, 64, 12)
    ctx.fill()
    text(ctx, "fx", x + 20, y + 43, 26, MUTED, align="left", alpha=a)
    xx = x + 70
    for s, col in segs:
        xx += text(ctx, s, xx, y + 44, 32, col, align="left", mono=True, alpha=a)


def tick(ctx, x, y, r, a, color=TEAL):
    ctx.set_source_rgba(*color, a)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(*BG, a)
    ctx.set_line_width(r * 0.24)
    ctx.move_to(x - r * 0.45, y)
    ctx.line_to(x - r * 0.1, y + r * 0.38)
    ctx.line_to(x + r * 0.5, y - r * 0.42)
    ctx.stroke()


def checkbox(ctx, x, y, label, on, a=1.0):
    ctx.set_source_rgba(*(SELB if on else (1, 1, 1)), a)
    rrect(ctx, x, y - 30, 36, 36, 6)
    ctx.fill()
    if on:
        ctx.set_source_rgba(1, 1, 1, a)
        ctx.set_line_width(5)
        ctx.move_to(x + 8, y - 12)
        ctx.line_to(x + 15, y - 4)
        ctx.line_to(x + 29, y - 22)
        ctx.stroke()
    text(ctx, label, x + 54, y, 32, INK, bold=False, align="left", alpha=a)


def render_long(frame_fn, dur, out, stills=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, LW, LH)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    def draw(t):
        ctx.set_source_rgb(*BG)
        ctx.paint()
        ctx.set_source_rgb(*TEAL)
        ctx.rectangle(0, 0, LW * t / dur, 8)
        ctx.fill()
        frame_fn(ctx, t)

    if stills:
        for t in stills:
            draw(t)
            surf.write_to_png(f"{out}_{t:05.1f}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{LW}x{LH}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        draw(i / FPS)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()


# ---------------- sound for long videos: narration, a recurring theme tune, SFX ----------------
import os, wave
import numpy as np
from scipy.signal import resample_poly

SR = 48000
THEME_BPM = 112
# The Grid Tricks long-video theme. Same tune in every long video so viewers recognise it.
# C major, I-V-vi-IV, 2-bar call and 2-bar answer on 8th notes (MIDI numbers, None = rest).
THEME_CHORDS = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]
THEME_HOOK = [[76, None, 79, None, 81, 79, 76, None], [74, None, 76, 74, 71, None, 67, None],
              [72, None, 76, None, 81, 79, 76, None], [77, 76, 74, None, 72, None, None, None]]


def _tone(f, sec, kind="sine", decay=3.0):
    x = np.arange(max(1, int(sec * SR))) / SR
    if kind == "pluck":
        s = sum(np.sin(2 * np.pi * f * h * x) / (h * h) for h in range(1, 6))
    elif kind == "ep":
        s = sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (1 + h * 2)) / h for h in (1, 2, 3))
    elif kind == "bell":
        s = np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * f * 3 * x) * np.exp(-x * 12)
    else:
        s = np.sin(2 * np.pi * f * x)
    return s * np.minimum(1, x / 0.004) * np.exp(-x * decay)


def _add(buf, at, sig, gain):
    i = int(at * SR)
    if 0 <= i < len(buf):
        j = min(len(buf), i + len(sig))
        buf[i:j] += sig[: j - i] * gain


def theme_stems(dur):
    """Returns (bed, lead): bed = chords, bass and drums; lead = the hook melody."""
    rng = np.random.default_rng(2027)
    N = int(dur * SR)
    bed, lead = np.zeros(N), np.zeros(N)
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    beat = 60 / THEME_BPM
    bar = beat * 4
    kt = np.arange(int(0.3 * SR)) / SR
    kick = np.sin(2 * np.pi * (48 + 110 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 10)
    n = rng.standard_normal(int(0.2 * SR))
    clap = np.diff(n, prepend=0) * np.exp(-np.arange(len(n)) / SR * 24)
    hat = np.diff(n[:2400], prepend=0) * np.exp(-np.arange(2400) / SR * 85)
    for b in range(int(dur / bar) + 1):
        st = b * bar
        ch = THEME_CHORDS[b % 4]
        for k in range(4):                          # off-beat chord stabs, bright and bouncy
            for m in ch:
                _add(bed, st + k * beat + beat / 2, _tone(midi(m + 12), 0.3, "ep", 7), 0.045)
        for k in range(8):                          # driving 8th-note bass
            _add(bed, st + k * beat / 2, _tone(midi(ch[0] - 12), beat * 0.45, "sine", 6), 0.14)
        for k in range(4):
            _add(bed, st + k * beat, kick, 0.45)
            if k % 2:
                _add(bed, st + k * beat, clap, 0.16)
        for k in range(8):
            _add(bed, st + k * beat / 2 + beat / 4, hat, 0.05)
        for k, m in enumerate(THEME_HOOK[b % 4]):   # the hook, doubled an octave up with a bell
            if m is not None:
                _add(lead, st + k * beat / 2, _tone(midi(m), beat * 0.8, "pluck", 4), 0.09)
                _add(lead, st + k * beat / 2, _tone(midi(m + 12), beat * 0.8, "bell", 5), 0.03)
    return bed, lead


def sfx_track(dur, clicks=(), whooshes=(), pops=(), dings=(), seed=7):
    rng = np.random.default_rng(seed)
    N = int(dur * SR)
    out = np.zeros(N)
    for tc in clicks:
        n = int(0.025 * SR)
        s = rng.standard_normal(n)
        _add(out, tc, np.diff(s, prepend=0) * np.exp(-np.arange(n) / SR * 260), 0.3)
    for tw in whooshes:
        n = int(0.45 * SR)
        s = rng.standard_normal(n)
        x = np.linspace(0, 1, n)
        lp = np.convolve(s, np.ones(24) / 24, mode="same")
        _add(out, max(0, tw - 0.2), (lp * (1 - x) + (s - lp) * 0.5 * x) * np.sin(np.pi * x) ** 2, 0.18)
    for tp in pops:
        x = np.arange(int(0.18 * SR)) / SR
        _add(out, tp, np.sin(2 * np.pi * (300 + 900 * np.exp(-x * 30)) * x) * np.exp(-x * 22), 0.16)
    for td, f in dings:
        x = np.arange(int(0.7 * SR)) / SR
        _add(out, td, (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * 6), 0.18)
    return out


def tts_lines(lines, cache_dir, voice="af_heart", speed=1.0):
    """Natural voice with Kokoro-82M (Apache-2.0), run locally. Needs in GT_TTS_DIR (default cache_dir):
    kokoro-q8.onnx (npm package kokoro-q8-shards, joined) and voices.npz (from the npm package kokoro-js voices/).
    Returns one 48 kHz numpy array per line. Results are cached by text."""
    import hashlib
    import soundfile as sf
    base = os.environ.get("GT_TTS_DIR", cache_dir)
    os.makedirs(cache_dir, exist_ok=True)
    k, out = None, []
    for s in lines:
        h = hashlib.sha1(f"{voice}|{speed}|{s}".encode()).hexdigest()[:16]
        p = os.path.join(cache_dir, f"vo_{h}.wav")
        if not os.path.exists(p):
            if k is None:
                from kokoro_onnx import Kokoro
                k = Kokoro(os.path.join(base, "kokoro-q8.onnx"), os.path.join(base, "voices.npz"))
            a, sr = k.create(s, voice=voice, speed=speed, lang="en-us")
            sf.write(p, a, sr)
        a, sr = sf.read(p)
        a = resample_poly(a, SR, sr)
        nz = np.nonzero(np.abs(a) > 0.01)[0]       # trim leading/trailing silence
        out.append(a[max(0, nz[0] - 1200): nz[-1] + 2400] if len(nz) else a)
    return out


class Timeline:
    """Fits the visuals to the narration. windows = [(visual_start, visual_end, text, delay)], back to back.
    Each window lasts as long as its visual part or its spoken line (plus delay and a short pause),
    whichever is longer; the visuals inside it are stretched to match."""

    def __init__(self, windows, voices, pause=0.35):
        self.v, self.r, self.vo = [], [], []
        t = 0.0
        for (va, vb, s, delay), a in zip(windows, voices):
            d = max(vb - va, delay + (len(a) / SR + pause if s else 0))
            self.v.append((va, vb))
            self.r.append((t, t + d))
            if s:
                self.vo.append((t + delay, a))
            t += d
        self.dur = t

    def visual(self, t):
        for (va, vb), (ra, rb) in zip(self.v, self.r):
            if t < rb:
                return va + (vb - va) * clamp((t - ra) / (rb - ra))
        return self.v[-1][1]

    def real(self, tv):
        for (va, vb), (ra, rb) in zip(self.v, self.r):
            if tv < vb:
                return ra + (rb - ra) * clamp((tv - va) / (vb - va))
        return self.dur

    def voice_track(self):
        N = int(self.dur * SR)
        vo, env = np.zeros(N), np.zeros(N)
        for at, a in self.vo:
            _add(vo, at, a, 1.0)
            i, j = int(at * SR), min(N, int(at * SR) + len(a))
            env[i:j] = 1.0
        k = int(0.25 * SR)                          # smooth so the music dips and returns gently
        env = np.convolve(env, np.ones(k) / k, mode="same")
        return vo, np.clip(env * 1.4, 0, 1)


def mix_long(path, dur, voice, env, bed, lead, sfx):
    N = int(dur * SR)
    fit = lambda x: np.pad(x, (0, max(0, N - len(x))))[:N]
    voice, env, bed, lead, sfx = map(fit, (voice, env, bed, lead, sfx))
    t = np.arange(N) / SR
    fade = np.clip(t / 0.3, 0, 1) * np.clip((dur - t) / 2.0, 0, 1)
    music = (bed * (1 - 0.8 * env) + lead * (1 - env)) * fade
    mix = voice * 1.0 + music * 0.55 + sfx * (1 - 0.5 * env)
    mix /= np.max(np.abs(mix)) / 0.9
    pcm = (np.stack([mix, mix], axis=1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
