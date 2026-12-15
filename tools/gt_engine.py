"""Shared drawing + audio engine for Grid Tricks Shorts."""
import math, subprocess, wave, json
import numpy as np
import cairocffi as cairo
from collections import namedtuple

W, H, FPS = 1080, 1920, 30
SANS, MONO = "Inter", "DejaVu Sans Mono"
BG = (0.06, 0.09, 0.16)
WHITE = (1, 1, 1)
MUTED = (0.62, 0.68, 0.78)
RED = (0.96, 0.36, 0.36)
TEAL = (0.18, 0.83, 0.75)
BLUE = (0.30, 0.55, 0.98)
GREEN = (0.20, 0.78, 0.40)
YELLOW = (1.0, 0.84, 0.25)
GRID = (0.80, 0.83, 0.88)
HEAD = (0.93, 0.94, 0.96)
INK = (0.12, 0.14, 0.18)
GHOST = (0.62, 0.64, 0.70)

_E = namedtuple("E", "x_bearing y_bearing width height x_advance y_advance")


def TE(ctx, s):
    return _E(*ctx.text_extents(s))


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def pop(t):
    t = clamp(t)
    return 1 + 0.18 * math.sin(t * math.pi) * (1 - t) if t < 1 else 1


def font(ctx, size, bold=True, mono=False):
    ctx.select_font_face(MONO if mono else SANS, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def text(ctx, s, x, y, size, color, bold=True, align="center", alpha=1.0, mono=False, scale=1.0):
    font(ctx, size * scale, bold, mono)
    ext = TE(ctx, s)
    if align == "center":
        tx = x - (ext.width / 2 + ext.x_bearing)
    elif align == "right":
        tx = x - ext.x_advance
    else:
        tx = x
    ctx.set_source_rgba(*color, alpha)
    ctx.move_to(tx, y)
    ctx.show_text(s)
    return ext.x_advance


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def title(ctx, t, line1, line2, c2, start):
    a = ease((t - start) / 0.35)
    s = pop((t - start) / 0.5)
    text(ctx, line1, W / 2, 250, 78, WHITE, alpha=a, scale=s)
    text(ctx, line2, W / 2, 360, 104, c2, alpha=a, scale=s)


def caption(ctx, t, s, start, end, color=WHITE):
    if not (start <= t < end):
        return
    a = ease((t - start) / 0.25) * (1 - ease((t - (end - 0.25)) / 0.25))
    font(ctx, 52)
    bw = TE(ctx, s).x_advance + 70
    ctx.set_source_rgba(0, 0, 0, 0.55 * a)
    rrect(ctx, W / 2 - bw / 2, 1585, bw, 96, 22)
    ctx.fill()
    text(ctx, s, W / 2, 1650, 52, color, alpha=a, scale=pop((t - start) / 0.4))


def keycaps(ctx, t, keys, start, y=1380):
    """Animated keyboard shortcut, e.g. ["Ctrl", "T"]."""
    a = ease((t - start) / 0.3)
    if a <= 0:
        return
    press = clamp((t - start - 0.35) / 0.15) * (1 - clamp((t - start - 0.6) / 0.2))
    font(ctx, 60)
    widths = [max(150, TE(ctx, k).x_advance + 70) for k in keys]
    gap = 90
    total = sum(widths) + gap * (len(keys) - 1)
    x = W / 2 - total / 2
    for i, (k, w) in enumerate(zip(keys, widths)):
        dy = 10 * press
        ctx.set_source_rgba(0.02, 0.03, 0.06, a)
        rrect(ctx, x, y + 14, w, 120, 18)
        ctx.fill()
        ctx.set_source_rgba(0.93, 0.95, 0.98, a)
        rrect(ctx, x, y + dy, w, 120, 18)
        ctx.fill()
        text(ctx, k, x + w / 2, y + dy + 80, 56, INK, alpha=a)
        if i < len(keys) - 1:
            text(ctx, "+", x + w + gap / 2, y + 82, 64, WHITE, alpha=a)
        x += w + gap


def benefits(ctx, t, items, start):
    a0 = ease((t - start) / 0.4)
    ctx.set_source_rgba(*BG, 0.9 * a0)
    ctx.rectangle(0, 470, W, 1100)
    ctx.fill()
    for i, (st, s) in enumerate(items):
        a = ease((t - st) / 0.35)
        if a <= 0:
            continue
        y = 720 + i * 230
        ctx.set_source_rgba(*TEAL, a)
        ctx.arc(170, y - 22, 52, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgba(*BG, a)
        ctx.set_line_width(12)
        ctx.move_to(146, y - 22)
        ctx.line_to(164, y - 2)
        ctx.line_to(198, y - 44)
        ctx.stroke()
        text(ctx, s, 250, y, 54, WHITE, align="left", alpha=a)


def outro(ctx, t, start, works_line1, works_line2):
    a = ease((t - start) / 0.4)
    text(ctx, works_line1, W / 2, 640, 44, MUTED, bold=False, alpha=a)
    if works_line2:
        text(ctx, works_line2, W / 2, 705, 44, MUTED, bold=False, alpha=a)
    text(ctx, "Follow for", W / 2, 930, 86, WHITE, alpha=a, scale=pop((t - start - 0.2) / 0.5))
    text(ctx, "1 Excel trick", W / 2, 1050, 96, TEAL, alpha=a, scale=pop((t - start - 0.4) / 0.5))
    text(ctx, "a day", W / 2, 1170, 86, WHITE, alpha=a, scale=pop((t - start - 0.6) / 0.5))
    caption(ctx, t, "Save this for later", start + 1.4, start + 4.2, YELLOW)


def progress(ctx, t, dur):
    ctx.set_source_rgb(*TEAL)
    ctx.rectangle(0, 0, W * t / dur, 10)
    ctx.fill()


def render(frame_fn, dur, out, stills=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)

    def draw(t):
        ctx.set_source_rgb(*BG)
        ctx.paint()
        progress(ctx, t, dur)
        frame_fn(ctx, t)

    if stills:
        for t in stills:
            draw(t)
            surf.write_to_png(f"{out}_{t:05.1f}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for i in range(int(dur * FPS)):
        draw(i / FPS)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()


# ---------------- audio ----------------
SR = 48000


def make_audio(path, dur, clicks=(), whooshes=(), pops=(), dings=(), seed=7):
    rng = np.random.default_rng(seed)
    N = int(SR * dur)
    t_all = np.arange(N) / SR
    music = np.zeros(N)
    sfx = np.zeros(N)

    def add(buf, start, sig, gain=1.0):
        i = int(start * SR)
        if i >= N or i < 0:
            return
        j = min(N, i + len(sig))
        buf[i:j] += sig[: j - i] * gain

    def env(n, a=0.005, r=0.1):
        e = np.ones(n)
        na, nr = max(1, int(a * SR)), max(1, int(r * SR))
        e[:na] = np.linspace(0, 1, na)
        e[-nr:] *= np.linspace(1, 0, nr)
        return e

    midi = lambda m: 440 * 2 ** ((m - 69) / 12)
    beat = 60 / 96
    bar = beat * 4
    chords = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]]
    bass = [45, 41, 36, 43]
    for b in range(int(dur / bar) + 1):
        c = chords[b % 4]
        st = b * bar
        tt = np.arange(int(bar * SR)) / SR
        for m in c:
            s = np.sin(2 * np.pi * midi(m) * tt) + 0.3 * np.sin(2 * np.pi * midi(m) * 2.003 * tt)
            add(music, st, s * env(len(tt), 0.25, 0.4), 0.05)
        for off in (0, beat * 1.5, beat * 2.5):
            te = np.arange(int(0.6 * SR)) / SR
            for m in c:
                f = midi(m + 12)
                s = sum(np.sin(2 * np.pi * f * h * te) * np.exp(-te * (2 + h * 2)) / h for h in (1, 2, 3))
                add(music, st + off, s * env(len(te), 0.003, 0.3), 0.035)
        tb = np.arange(int(beat * 1.8 * SR)) / SR
        bl = np.sin(2 * np.pi * midi(bass[b % 4]) * tb) * env(len(tb), 0.01, 0.3)
        add(music, st, bl, 0.16)
        add(music, st + beat * 2, bl, 0.12)
    kt = np.arange(int(0.3 * SR)) / SR
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-kt * 25)) * kt) * np.exp(-kt * 12)
    hat = rng.standard_normal(int(0.05 * SR))
    hat = np.diff(hat, prepend=0) * np.exp(-np.arange(len(hat)) / SR * 80)
    sn = rng.standard_normal(int(0.2 * SR))
    snare = (np.diff(sn, prepend=0) * 0.6 + np.sin(2 * np.pi * 190 * np.arange(len(sn)) / SR)) * np.exp(-np.arange(len(sn)) / SR * 18)
    for i in range(int(dur / beat) + 1):
        tb_ = i * beat
        if i % 4 == 0 or (i % 8 == 6):
            add(music, tb_, kick, 0.5)
        if i % 4 in (1, 3):
            add(music, tb_, snare, 0.12)
        add(music, tb_ + beat * 0.5 + 0.03, hat, 0.05)
        add(music, tb_, hat, 0.03)
    music *= np.clip(t_all / 1.0, 0, 1) * np.clip((dur - t_all) / 1.5, 0, 1)

    def click():
        n = int(0.025 * SR)
        s = rng.standard_normal(n)
        return np.diff(s, prepend=0) * np.exp(-np.arange(n) / SR * 260)

    def whoosh(length=0.45):
        n = int(length * SR)
        s = rng.standard_normal(n)
        tt = np.linspace(0, 1, n)
        lp = np.convolve(s, np.ones(24) / 24, mode="same")
        return (lp * (1 - tt) + (s - lp) * 0.5 * tt) * np.sin(np.pi * tt) ** 2

    def popf():
        n = int(0.18 * SR)
        tt = np.arange(n) / SR
        return np.sin(2 * np.pi * (300 + 900 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 22)

    def ding(freq):
        n = int(0.7 * SR)
        tt = np.arange(n) / SR
        return (np.sin(2 * np.pi * freq * tt) + 0.4 * np.sin(2 * np.pi * freq * 2.76 * tt)) * np.exp(-tt * 6)

    for tc in clicks:
        add(sfx, tc + rng.uniform(-0.01, 0.01), click(), 0.35 * rng.uniform(0.7, 1.0))
    for tw in whooshes:
        add(sfx, max(0, tw - 0.2), whoosh(), 0.22)
    for tp in pops:
        add(sfx, tp, popf(), 0.22)
    for i, (td, f) in enumerate(dings):
        add(sfx, td, ding(f), 0.25)
    mix = music + sfx
    mix /= np.max(np.abs(mix)) / 0.85
    pcm = (np.stack([mix, mix], axis=1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def mux(video, audio, out):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
