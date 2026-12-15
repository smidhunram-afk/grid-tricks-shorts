import sys, math, random
import cairocffi as cairo
from gt_engine import (W, H, FPS, TE, clamp, ease, pop, rrect, render, make_audio, mux)

DUR = 56.0
PAPER = (0.965, 0.937, 0.874)
INK = (0.10, 0.09, 0.08)
RED = (0.78, 0.16, 0.12)
BLUE = (0.13, 0.33, 0.62)
SOFT = (0.45, 0.42, 0.38)
HAND = "Caveat"

random.seed(4)


def hfont(ctx, size, bold=True):
    ctx.select_font_face(HAND, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def write(ctx, s, x, y, size, color=INK, t=1.0, align="center", bold=True, alpha=1.0):
    """Handwritten text revealed left-to-right as t goes 0→1."""
    if t <= 0:
        return
    hfont(ctx, size, bold)
    e = TE(ctx, s)
    if align == "center":
        tx = x - (e.width / 2 + e.x_bearing)
    elif align == "right":
        tx = x - e.x_advance
    else:
        tx = x
    ctx.save()
    ctx.rectangle(tx - 10, y - size * 1.2, (e.x_advance + 20) * clamp(t), size * 1.8)
    ctx.clip()
    ctx.set_source_rgba(*color, alpha)
    ctx.move_to(tx, y)
    ctx.show_text(s)
    ctx.restore()
    return tx, e.x_advance


_wob = {}


def wobble(key, pts, amp=3.0, steps=6):
    if key not in _wob:
        rng = random.Random(hash(key) & 0xffff)
        out = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            for i in range(steps):
                f = i / steps
                out.append((x1 + (x2 - x1) * f + rng.uniform(-amp, amp), y1 + (y2 - y1) * f + rng.uniform(-amp, amp)))
        out.append(pts[-1])
        _wob[key] = out
    return _wob[key]


def stroke(ctx, key, pts, t, width=5, color=INK, amp=2.5, alpha=1.0):
    if t <= 0:
        return
    p = wobble(key, pts, amp)
    n = max(2, int(len(p) * clamp(t)))
    ctx.set_source_rgba(*color, alpha)
    ctx.set_line_width(width)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*p[0])
    for q in p[1:n]:
        ctx.line_to(*q)
    ctx.stroke()


def circle_pts(cx, cy, r, n=40, start=0):
    return [(cx + r * math.cos(start + 2 * math.pi * i / n), cy + r * math.sin(start + 2 * math.pi * i / n)) for i in range(n + 1)]


def stick(ctx, key, x, y, s, t, color=INK):
    """Little stick figure, drawn progressively."""
    stroke(ctx, key + "h", circle_pts(x, y - 70 * s, 18 * s), clamp(t * 4), 4, color, 1.2)
    stroke(ctx, key + "b", [(x, y - 52 * s), (x, y)], clamp(t * 4 - 1), 4, color, 1.2)
    stroke(ctx, key + "a", [(x - 28 * s, y - 30 * s), (x, y - 40 * s), (x + 28 * s, y - 30 * s)], clamp(t * 4 - 2), 4, color, 1.2)
    stroke(ctx, key + "l", [(x - 22 * s, y + 45 * s), (x, y), (x + 22 * s, y + 45 * s)], clamp(t * 4 - 3), 4, color, 1.2)


def paper(ctx):
    ctx.set_source_rgb(*PAPER)
    ctx.paint()
    # faint grain lines
    rng = random.Random(1)
    ctx.set_line_width(1)
    for i in range(60):
        y = rng.uniform(0, H)
        ctx.set_source_rgba(0.6, 0.55, 0.45, 0.06)
        ctx.move_to(0, y)
        ctx.line_to(W, y + rng.uniform(-8, 8))
        ctx.stroke()


def frame(ctx, t):
    paper(ctx)
    # progress bar in ink
    ctx.set_source_rgba(*INK, 0.8)
    ctx.rectangle(0, 0, W * t / DUR, 8)
    ctx.fill()

    if t < 4.5:
        write(ctx, "It doesn't take", W / 2, 520, 110, INK, ease(t / 0.8))
        write(ctx, "21 days", W / 2, 720, 210, INK, ease((t - 0.6) / 0.6))
        stroke(ctx, "x1", [(270, 690), (820, 620)], ease((t - 1.6) / 0.4), 14, RED, 4)
        write(ctx, "to build a habit", W / 2, 900, 110, INK, ease((t - 2.2) / 0.8))
        write(ctx, "so where did that number come from?", W / 2, 1300, 58, SOFT, ease((t - 3.2) / 1.0), bold=False)
    elif t < 13.0:
        write(ctx, "1960. A plastic surgeon", W / 2, 330, 80, INK, ease((t - 4.6) / 0.9))
        write(ctx, "named Maxwell Maltz", W / 2, 430, 80, INK, ease((t - 5.2) / 0.9))
        # a book
        k = ease((t - 5.8) / 1.2)
        stroke(ctx, "bk", [(300, 620), (780, 620), (780, 1080), (300, 1080), (300, 620)], k, 6)
        stroke(ctx, "bs", [(340, 620), (340, 1080)], k, 4)
        write(ctx, "Psycho-", 560, 790, 78, INK, ease((t - 6.8) / 0.6))
        write(ctx, "Cybernetics", 560, 880, 78, INK, ease((t - 7.2) / 0.6))
        write(ctx, "noticed patients needed", W / 2, 1270, 64, INK, ease((t - 8.4) / 0.9), bold=False)
        write(ctx, "\"a minimum of about 21 days\"", W / 2, 1360, 68, BLUE, ease((t - 9.2) / 1.0))
        write(ctx, "to get used to a new face", W / 2, 1450, 64, INK, ease((t - 10.2) / 0.9), bold=False)
    elif t < 22.0:
        write(ctx, "Then people repeated it...", W / 2, 420, 84, INK, ease((t - 13.1) / 0.9))
        write(ctx, "\"a minimum of about 21 days\"", W / 2, 700, 72, BLUE, 1.0 if t > 13.1 else 0)
        # strike out "a minimum of about"
        stroke(ctx, "st", [(175, 680), (680, 680)], ease((t - 14.8) / 0.5), 9, RED, 2)
        write(ctx, "...and dropped the key words.", W / 2, 900, 70, SOFT, ease((t - 15.6) / 0.8), bold=False)
        write(ctx, "\"21 days to build a habit\"", W / 2, 1150, 84, INK, ease((t - 17.2) / 1.0))
        stroke(ctx, "uline", [(180, 1180), (900, 1175)], ease((t - 18.4) / 0.5), 5, RED, 3)
        write(ctx, "The myth was born.", W / 2, 1400, 92, RED, ease((t - 19.2) / 0.8))
    elif t < 36.0:
        write(ctx, "2009: researchers actually", W / 2, 300, 72, INK, ease((t - 22.1) / 0.9))
        write(ctx, "tested it", W / 2, 390, 72, INK, ease((t - 22.6) / 0.6))
        # stick people
        for i in range(8):
            stick(ctx, f"p{i}", 160 + i * 108, 600, 0.9, ease((t - 23.2 - i * 0.12) / 0.8))
        write(ctx, "96 people. One new daily habit.", W / 2, 760, 58, INK, ease((t - 24.4) / 1.0), bold=False)
        write(ctx, "Tracked for 12 weeks.", W / 2, 840, 58, INK, ease((t - 25.2) / 0.8), bold=False)
        # chart: automaticity curve
        x0, y0, cw, ch = 170, 1420, 740, 420
        ax = ease((t - 26.2) / 0.6)
        stroke(ctx, "ax", [(x0, y0 - ch), (x0, y0), (x0 + cw, y0)], ax, 5)
        write(ctx, "how automatic it feels", x0 + 10, y0 - ch - 20, 44, SOFT, ax, align="left", bold=False)
        write(ctx, "days", x0 + cw, y0 + 60, 44, SOFT, ax, align="right", bold=False)
        pts = []
        for d in range(0, 121, 4):
            v = 1 - math.exp(-d / 22.0)
            pts.append((x0 + cw * d / 120, y0 - ch * 0.92 * v))
        stroke(ctx, "curve", pts, ease((t - 26.8) / 2.5), 7, BLUE, 1.5)
        mx = x0 + cw * 66 / 120
        stroke(ctx, "m66", [(mx, y0), (mx, y0 - ch * 0.92 * (1 - math.exp(-66 / 22.0)))], ease((t - 29.6) / 0.5), 5, RED, 2)
        write(ctx, "66 days", mx, y0 + 60, 64, RED, ease((t - 30.0) / 0.6))
        write(ctx, "On average: about 66 days.", W / 2, 1620, 76, INK, ease((t - 31.0) / 1.0))
        write(ctx, "Three times longer than the myth.", W / 2, 1710, 56, SOFT, ease((t - 32.4) / 1.0), bold=False)
    elif t < 44.0:
        write(ctx, "And it varied a lot", W / 2, 420, 92, INK, ease((t - 36.1) / 0.9))
        y = 900
        k = ease((t - 37.0) / 1.2)
        stroke(ctx, "nl", [(140, y), (940, y)], k, 6)
        def at(d):
            return 140 + 800 * d / 260
        for d, lab, st, col in ((18, "18 days", 37.8, BLUE), (66, "66", 38.6, RED), (254, "254 days", 39.4, BLUE)):
            a = ease((t - st) / 0.4)
            if a > 0:
                ctx.set_source_rgba(*col, a)
                ctx.arc(at(d), y, 16, 0, 2 * math.pi)
                ctx.fill()
                write(ctx, lab, at(d), y + 90, 60, col, a, align="center")
        write(ctx, "Simple habits (a glass of water)", W / 2, 1200, 56, INK, ease((t - 40.4) / 1.0), bold=False)
        write(ctx, "stuck faster than harder ones", W / 2, 1280, 56, INK, ease((t - 41.0) / 1.0), bold=False)
        write(ctx, "(like daily exercise).", W / 2, 1360, 56, INK, ease((t - 41.6) / 0.8), bold=False)
    elif t < 50.0:
        write(ctx, "Missed a day?", W / 2, 560, 120, INK, ease((t - 44.1) / 0.7))
        write(ctx, "It barely mattered.", W / 2, 760, 100, BLUE, ease((t - 45.2) / 0.9))
        stroke(ctx, "tick", [(420, 1050), (500, 1140), (680, 940)], ease((t - 46.4) / 0.5), 16, BLUE, 3)
        write(ctx, "What mattered: keep repeating it", W / 2, 1350, 60, INK, ease((t - 47.2) / 1.0), bold=False)
        write(ctx, "in the same place, at the same time.", W / 2, 1430, 60, INK, ease((t - 47.9) / 1.0), bold=False)
    else:
        write(ctx, "Habits take months,", W / 2, 600, 100, INK, ease((t - 50.1) / 0.8))
        write(ctx, "not weeks.", W / 2, 720, 100, RED, ease((t - 50.6) / 0.6))
        write(ctx, "Keep going.", W / 2, 880, 90, INK, ease((t - 51.2) / 0.6))
        write(ctx, "Follow for one mind fact a day", W / 2, 1180, 64, BLUE, ease((t - 52.0) / 0.9))
        write(ctx, "Source: Lally et al., European Journal of", W / 2, 1560, 40, SOFT, ease((t - 52.6) / 0.8), bold=False)
        write(ctx, "Social Psychology (2010)", W / 2, 1610, 40, SOFT, ease((t - 52.9) / 0.8), bold=False)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[],
                   whooshes=[0.0, 4.5, 13.0, 22.0, 36.0, 44.0, 50.0],
                   pops=[1.6, 14.8, 19.2, 30.0, 37.8, 38.6, 39.4, 46.4],
                   dings=[(31.0, 1319), (45.2, 1568), (50.6, 1760)], seed=9)
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
