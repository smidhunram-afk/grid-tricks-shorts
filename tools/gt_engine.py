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



# ---------------- original music: a different track per Short ----------------
STYLES = ["lofi", "house", "synthwave", "pluck", "pop", "ambient"]
PROGRESSIONS = [  # scale degrees (0-based) of chord roots, in a major key
    [5, 3, 0, 4],   # vi IV I V
    [0, 4, 5, 3],   # I V vi IV
    [1, 4, 0, 5],   # ii V I vi
    [0, 5, 3, 4],   # I vi IV V
    [5, 4, 3, 4],   # vi V IV V
    [0, 3, 5, 4],   # I IV vi V
]
MAJOR = [0, 2, 4, 5, 7, 9, 11]


def music_spec(music_seed):
    """Deterministic style/tempo/key/progression for a Short number."""
    s = int(music_seed)
    r = np.random.default_rng(s * 104729 + 7)
    style = STYLES[s % len(STYLES)]  # neighbouring Shorts always get a different style
    prog = PROGRESSIONS[int(r.integers(0, len(PROGRESSIONS)))]
    key = int(r.integers(0, 12))
    bpm = {"lofi": 88, "house": 118, "synthwave": 100, "pluck": 92, "pop": 110, "ambient": 76}[style]
    bpm += int(r.integers(-6, 7))
    return {"style": style, "prog": prog, "key": key, "bpm": bpm}


def make_music(dur, music_seed):
    spec = music_spec(music_seed)
    rng = np.random.default_rng(int(music_seed) * 7919 + 13)
    N = int(SR * dur)
    out = np.zeros(N)
    midi = lambda m: 440 * 2 ** ((m - 69) / 12)

    def add(at, sig, gain):
        i = int(at * SR)
        if 0 <= i < N:
            j = min(N, i + len(sig))
            out[i:j] += sig[: j - i] * gain

    def tt(sec):
        return np.arange(max(1, int(sec * SR))) / SR

    def env(x, a, d):
        return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x * d)

    def tone(f, sec, kind, decay):
        x = tt(sec)
        if kind == "sine":
            s = np.sin(2 * np.pi * f * x)
        elif kind == "ep":
            s = sum(np.sin(2 * np.pi * f * h * x) * np.exp(-x * (1 + h * 2)) / h for h in (1, 2, 3))
        elif kind == "saw":
            s = sum(np.sin(2 * np.pi * f * h * x) / h for h in range(1, 7))
        elif kind == "pluck":
            s = sum(np.sin(2 * np.pi * f * h * x) / (h * h) for h in range(1, 6))
        elif kind == "bell":
            s = np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 2.76 * x)
        else:
            s = np.sin(2 * np.pi * f * x)
        return s * env(x, 0.004 if kind != "saw" else 0.03, decay)

    key, bpm, style = spec["key"], spec["bpm"], spec["style"]
    beat = 60 / bpm
    bar = beat * 4
    root = 48 + key

    def chord(deg):
        notes = [MAJOR[(deg + k) % 7] + 12 * ((deg + k) // 7) for k in (0, 2, 4, 6)]
        return [root + n for n in notes]

    kt = tt(0.3)
    kick = np.sin(2 * np.pi * (48 + 100 * np.exp(-kt * 28)) * kt) * np.exp(-kt * 11)
    hn = rng.standard_normal(int(0.05 * SR))
    hat = np.diff(hn, prepend=0) * np.exp(-np.arange(len(hn)) / SR * 85)
    sn = rng.standard_normal(int(0.2 * SR))
    snare = (np.diff(sn, prepend=0) * 0.6 + np.sin(2 * np.pi * 185 * np.arange(len(sn)) / SR)) * np.exp(-np.arange(len(sn)) / SR * 18)
    clap = np.diff(sn, prepend=0) * np.exp(-np.arange(len(sn)) / SR * 25)

    melody_pool = [0, 2, 4, 7, 9, 12, 14]  # major pentatonic + octave
    motif = [int(rng.integers(0, len(melody_pool))) for _ in range(8)]

    for b in range(int(dur / bar) + 1):
        st = b * bar
        deg = spec["prog"][b % 4]
        c = chord(deg)
        bass_note = c[0] - 12
        if style == "lofi":
            for m in c:
                add(st, tone(midi(m), bar, "sine", 0.6), 0.04)
            for off in (0, beat * 1.5, beat * 2.5):
                for m in c:
                    add(st + off, tone(midi(m + 12), 0.6, "ep", 3), 0.03)
            add(st, tone(midi(bass_note), beat * 1.8, "sine", 1.2), 0.16)
            add(st + beat * 2, tone(midi(bass_note), beat * 1.8, "sine", 1.2), 0.12)
        elif style == "house":
            for k in range(4):
                for m in c[:3]:
                    add(st + k * beat + beat / 2, tone(midi(m + 12), 0.25, "pluck", 9), 0.05)
            for k in range(8):
                add(st + k * beat / 2, tone(midi(bass_note), beat / 2, "saw", 7), 0.06)
        elif style == "synthwave":
            for m in c:
                add(st, tone(midi(m), bar, "saw", 0.4), 0.015)
            for k in range(16):
                m = c[k % 4] + 12
                add(st + k * beat / 4, tone(midi(m), beat / 4, "pluck", 10), 0.05)
            for k in range(4):
                add(st + k * beat, tone(midi(bass_note), beat * 0.9, "saw", 3), 0.07)
        elif style == "pluck":
            pattern = [0, 1, 2, 3, 2, 1, 2, 3]
            for k, p in enumerate(pattern):
                add(st + k * beat / 2, tone(midi(c[p] + 12), 0.8, "pluck", 4), 0.07)
            add(st, tone(midi(bass_note), bar * 0.9, "sine", 0.9), 0.14)
        elif style == "pop":
            for k in (0, 1.5, 2, 3.5):
                for m in c[:3]:
                    add(st + k * beat, tone(midi(m + 12), 0.4, "ep", 5), 0.045)
            for k in range(4):
                add(st + k * beat, tone(midi(bass_note), beat * 0.8, "sine", 3), 0.15)
        else:  # ambient
            for m in c:
                add(st, tone(midi(m), bar * 1.1, "sine", 0.25), 0.035)
            add(st, tone(midi(bass_note), bar, "sine", 0.3), 0.1)
        # a short melody hook on top (every style except lofi pads are already busy)
        if style in ("pluck", "pop", "ambient", "house") and b % 2 == 1:
            for k, idx in enumerate(motif[:4] if b % 4 == 1 else motif[4:]):
                note = root + 24 + melody_pool[idx]
                add(st + k * beat, tone(midi(note), beat * 0.9, "bell" if style == "ambient" else "ep", 4), 0.045)

    nb = int(dur / beat) + 1
    for i in range(nb):
        at = i * beat
        if style == "lofi":
            if i % 4 == 0 or i % 8 == 6:
                add(at, kick, 0.5)
            if i % 4 in (1, 3):
                add(at, snare, 0.12)
            add(at + beat * 0.5 + 0.03, hat, 0.05)
        elif style == "house":
            add(at, kick, 0.6)
            if i % 2 == 1:
                add(at, clap, 0.2)
            add(at + beat / 2, hat, 0.12)
        elif style == "synthwave":
            if i % 2 == 0:
                add(at, kick, 0.55)
            else:
                add(at, snare, 0.2)
            add(at + beat / 2, hat, 0.05)
        elif style == "pluck":
            if i % 4 == 0:
                add(at, kick, 0.35)
            add(at + beat / 2, hat, 0.04)
        elif style == "pop":
            if i % 2 == 0:
                add(at, kick, 0.5)
            else:
                add(at, clap, 0.18)
            add(at + beat / 2, hat, 0.07)
        else:
            if i % 4 == 2:
                add(at, hat, 0.03)
    t_all = np.arange(N) / SR
    out *= np.clip(t_all / 1.0, 0, 1) * np.clip((dur - t_all) / 1.5, 0, 1)
    out = np.tanh(out * 1.5) / 1.5
    return out


def make_audio(path, dur, clicks=(), whooshes=(), pops=(), dings=(), seed=7, music_seed=None):
    """music_seed picks this Short's own track. Defaults to the number in the output
    file name (e.g. out07.wav -> 7), so every Short gets different music."""
    if music_seed is None:
        import re, os
        m = re.findall(r"\d+", os.path.basename(path))
        music_seed = int(m[0]) if m else seed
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

    music += make_music(dur, music_seed)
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
