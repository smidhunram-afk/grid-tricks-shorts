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
