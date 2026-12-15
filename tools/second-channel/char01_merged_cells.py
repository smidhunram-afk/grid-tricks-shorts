import sys, math, wave
import numpy as np
import cairocffi as cairo
from gt_engine import (W, H, FPS, SR, TE, clamp, ease, pop, rrect, render, mux, make_music, font, text)

DUR = 25.0
WALL = (0.93, 0.89, 0.80)
DESK = (0.55, 0.38, 0.24)
INK = (0.12, 0.12, 0.14)
GREEN = (0.13, 0.55, 0.30)
GREY = (0.36, 0.38, 0.43)

# (speaker, start, end, line)
LINES = [
    ("calc", 2.6, 5.0, "Why do you look so stressed?"),
    ("sheet", 5.2, 8.0, "Someone merged cells. AGAIN."),
    ("calc", 8.2, 10.2, "Monsters."),
    ("sheet", 10.4, 13.8, "Then they typed the totals in... by hand."),
    ("calc", 14.0, 16.4, "Not... the totals..."),
    ("sheet", 18.0, 21.0, "Tag the person who did this."),
]
FAINT_AT = 16.6
SHEET_X, CALC_X, BASE_Y = 290, 805, 1330


def talking(who, t):
    for s, a, b, line in LINES:
        if s == who and a <= t < b:
            chars = len(line)
            k = (t - a) / max(0.01, (b - a) * 0.75)
            return k < 1.0, line
    return False, None


def eyes(ctx, cx, cy, sep, r, look=0.0, blink=False, x_eyes=False):
    for dx in (-sep, sep):
        if x_eyes:
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(7)
            for s in (-1, 1):
                ctx.move_to(cx + dx - r * 0.6, cy - s * r * 0.6)
                ctx.line_to(cx + dx + r * 0.6, cy + s * r * 0.6)
            ctx.stroke()
            continue
        ctx.set_source_rgb(1, 1, 1)
        ctx.save()
        ctx.translate(cx + dx, cy)
        ctx.scale(1, 0.12 if blink else 1)
        ctx.arc(0, 0, r, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        if not blink:
            ctx.set_source_rgb(*INK)
            ctx.arc(cx + dx + look * r * 0.35, cy + r * 0.1, r * 0.48, 0, 2 * math.pi)
            ctx.fill()


def mouth(ctx, cx, cy, w, open_amt, frown=False):
    ctx.set_source_rgb(0.35, 0.08, 0.10)
    if open_amt > 0.05:
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(w, max(4, w * 0.9 * open_amt))
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    else:
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(6)
        if frown:
            ctx.arc_negative(cx, cy + w * 0.9, w * 0.8, -0.4, -math.pi + 0.4)
        else:
            ctx.arc(cx, cy - w * 0.6, w * 0.8, 0.5, math.pi - 0.5)
        ctx.stroke()


def mouth_open(t, speaking):
    if not speaking:
        return 0.0
    return 0.35 + 0.65 * abs(math.sin(t * 22)) * (0.6 + 0.4 * math.sin(t * 7))


def blinking(t, offset):
    return ((t + offset) % 3.7) < 0.12


def bubble(ctx, x, y, s, k, tail_right):
    font(ctx, 54)
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if TE(ctx, test).x_advance > 620 and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = test
    lines.append(cur)
    bw = max(TE(ctx, l).x_advance for l in lines) + 70
    bh = 70 * len(lines) + 50
    bx = min(max(30, x - bw / 2), W - bw - 30)
    by = y - bh
    a = ease(k * 4)
    ctx.set_source_rgba(1, 1, 1, a)
    rrect(ctx, bx, by, bw, bh, 30)
    ctx.fill()
    tx = x + (40 if tail_right else -40)
    ctx.move_to(tx - 26, by + bh - 2)
    ctx.line_to(x, by + bh + 50)
    ctx.line_to(tx + 26, by + bh - 2)
    ctx.close_path()
    ctx.fill()
    shown = int(clamp(k / 0.75) * len(s))
    count = 0
    for i, l in enumerate(lines):
        part = l[: max(0, shown - count)]
        count += len(l) + 1
        text(ctx, part, bx + 35, by + 78 + i * 70, 54, INK, align="left", alpha=a)


def spreadsheet(ctx, t):
    speaking, _ = talking("sheet", t)
    bounce = 10 * abs(math.sin(t * 9)) if speaking else 4 * math.sin(t * 2)
    x, y = SHEET_X, BASE_Y - bounce
    w, h = 440, 520
    ctx.set_source_rgb(*GREEN)
    rrect(ctx, x - w / 2, y - h, w, h, 36)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, 0.25)
    ctx.set_line_width(3)
    for i in range(1, 4):
        ctx.move_to(x - w / 2 + i * w / 4, y - h + 20)
        ctx.line_to(x - w / 2 + i * w / 4, y - 20)
    for j in range(1, 5):
        ctx.move_to(x - w / 2 + 20, y - h + j * h / 5)
        ctx.line_to(x + w / 2 - 20, y - h + j * h / 5)
    ctx.stroke()
    stressed = LINES[1][1] < t < LINES[4][2]
    look = 0.6 if t < LINES[5][1] else 0.0
    eyes(ctx, x, y - h * 0.66, 88, 56, look, blinking(t, 0.7))
    if stressed:  # worried brows
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(8)
        for s in (-1, 1):
            ctx.move_to(x + s * 145, y - h * 0.66 - 88)
            ctx.line_to(x + s * 38, y - h * 0.66 - 92)
        ctx.stroke()
    mouth(ctx, x, y - h * 0.32, 58, mouth_open(t, speaking), frown=stressed)
    # little feet
    ctx.set_source_rgb(*INK)
    for s in (-1, 1):
        rrect(ctx, x + s * 80 - 35, y - 6, 70, 28, 12)
        ctx.fill()


def calculator(ctx, t):
    speaking, _ = talking("calc", t)
    faint = clamp((t - FAINT_AT) / 0.6)
    bounce = 10 * abs(math.sin(t * 9)) if speaking else 4 * math.sin(t * 2 + 1)
    x, y = CALC_X, BASE_Y
    w, h = 360, 560
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 1 - 0.8 * ease(faint))
    ctx.translate(0, -bounce * (1 - faint))
    ctx.set_source_rgb(*GREY)
    rrect(ctx, -w / 2, -h, w, h, 32)
    ctx.fill()
    ctx.set_source_rgb(0.72, 0.84, 0.70)
    rrect(ctx, -w / 2 + 30, -h + 30, w - 60, 180, 16)
    ctx.fill()
    eyes(ctx, 0, -h + 110, 68, 44, -0.6, blinking(t, 1.9), x_eyes=faint > 0.5)
    for r_ in range(3):
        for c_ in range(3):
            ctx.set_source_rgb(0.86, 0.87, 0.9)
            rrect(ctx, -w / 2 + 42 + c_ * 96, -h + 260 + r_ * 86, 84, 66, 12)
            ctx.fill()
    if faint < 0.5:
        mouth(ctx, 0, -h + 178, 40, mouth_open(t, speaking))
    ctx.restore()


def frame(ctx, t):
    ctx.set_source_rgb(*WALL)
    ctx.paint()
    ctx.set_source_rgb(*DESK)
    ctx.rectangle(0, BASE_Y + 20, W, H - BASE_Y)
    ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.12)
    ctx.rectangle(0, BASE_Y + 20, W, 14)
    ctx.fill()
    a = ease(t / 0.4)
    text(ctx, "When someone", W / 2, 200, 76, INK, alpha=a)
    text(ctx, "merges cells...", W / 2, 300, 96, GREEN, alpha=a, scale=pop(t / 0.5))
    spreadsheet(ctx, t)
    calculator(ctx, t)
    for who, s, e, line in LINES:
        if s <= t < e:
            k = (t - s) / (e - s)
            if who == "sheet":
                bubble(ctx, SHEET_X + 60, 700, line, k, tail_right=False)
            else:
                bubble(ctx, CALC_X - 60, 640, line, k, tail_right=True)
    if FAINT_AT + 0.4 < t < FAINT_AT + 1.6:
        text(ctx, "*faints*", CALC_X, 1480, 60, INK, alpha=ease((t - FAINT_AT - 0.4) / 0.3))
    END = LINES[-1][2] + 0.2
    if t >= END:
        k = ease((t - END) / 0.4)
        ctx.set_source_rgba(1, 1, 1, 0.92 * k)
        rrect(ctx, 90, 520, W - 180, 520, 40)
        ctx.fill()
        text(ctx, "Follow for more", W / 2, 680, 72, INK, alpha=k, scale=pop((t - END - 0.1) / 0.5))
        text(ctx, "spreadsheet drama", W / 2, 790, 80, GREEN, alpha=k, scale=pop((t - END - 0.3) / 0.5))
        text(ctx, "Grid Tricks", W / 2, 940, 60, GREY, alpha=k)


def audio(path):
    n = int(SR * DUR)
    voice = np.zeros(n)
    rng = np.random.default_rng(5)

    def blip(at, f):
        L = int(0.07 * SR)
        x = np.arange(L) / SR
        s = (np.sign(np.sin(2 * np.pi * f * x)) * 0.5 + np.sin(2 * np.pi * f * x)) * np.exp(-x * 30) * np.minimum(1, x * 500)
        i = int(at * SR)
        j = min(n, i + L)
        voice[i:j] += s[: j - i] * 0.16

    for who, s, e, line in LINES:
        base = 330 if who == "sheet" else 520
        span = (e - s) * 0.75
        letters = [c for c in line if c.isalpha()]
        step = span / max(1, len(line))
        for i, ch in enumerate(line):
            if ch.isalpha() and i % 2 == 0:
                blip(s + i * step, base * (1 + rng.uniform(-0.12, 0.18)))
    # faint: falling slide whistle
    L = int(0.6 * SR)
    x = np.arange(L) / SR
    f = 900 * np.exp(-x * 2.2)
    slide = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 2)
    i = int(FAINT_AT * SR)
    voice[i:i + L] += slide * 0.2
    music = make_music(DUR, 4) * 0.45
    mix = voice + music
    mix /= np.max(np.abs(mix)) / 0.85
    pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        audio(out + ".wav")
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
