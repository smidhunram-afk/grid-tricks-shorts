import sys, math
from gt_engine import *

DUR = 25.0
DAILY, YEARS, RATE = 5, 30, 0.07
P = DAILY * 365 / 12           # monthly saving
r = RATE / 12
SAVED = DAILY * 365 * YEARS    # 54,750


def fv(months):
    return P * ((1 + r) ** months - 1) / r


INVESTED = fv(YEARS * 12)      # ~185,537
GROWTH = INVESTED - SAVED
GOLD = (1.0, 0.80, 0.30)


def dollars(v):
    return f"${v:,.0f}"


def counter(ctx, t, start, dur, target, y, size, color):
    k = ease((t - start) / dur)
    text(ctx, dollars(target * k), W / 2, y, size, color, scale=pop((t - start - dur) / 0.5) if t > start + dur else 1)


def chart(ctx, t, start, x0=110, y0=1420, w=860, h=560):
    prog = clamp((t - start) / 5.0)
    # axes
    ctx.set_source_rgba(*MUTED, 0.5)
    ctx.set_line_width(3)
    ctx.move_to(x0, y0 - h)
    ctx.line_to(x0, y0)
    ctx.line_to(x0 + w, y0)
    ctx.stroke()
    top = INVESTED * 1.08
    months = int(YEARS * 12 * prog)
    for series, col in (("saved", MUTED), ("inv", TEAL)):
        ctx.set_source_rgb(*col)
        ctx.set_line_width(8 if series == "inv" else 5)
        for m in range(0, months + 1, 3):
            v = fv(m) if series == "inv" else P * m
            x = x0 + w * m / (YEARS * 12)
            y = y0 - h * v / top
            (ctx.move_to if m == 0 else ctx.line_to)(x, y)
        ctx.stroke()
    for yr in (0, 10, 20, 30):
        text(ctx, f"{yr}y", x0 + w * yr / 30, y0 + 50, 30, MUTED, bold=False)
    a = ease((t - start - 5.0) / 0.4)
    if a > 0:
        text(ctx, "invested", x0 + w - 10, y0 - h * INVESTED / top - 25, 32, TEAL, align="right", alpha=a)
        text(ctx, "just saved", x0 + w - 10, y0 - h * SAVED / top - 25, 32, MUTED, align="right", alpha=a)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "$5 a day", "for 30 years = ?", YELLOW, 0.0)
        text(ctx, "$ ? ? ?", W / 2, 950, 170, WHITE, alpha=ease((t - 0.5) / 0.4), scale=pop((t - 0.5) / 0.5))
        caption(ctx, t, "The answer surprises people", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Just saving it", "UNDER THE BED", MUTED, 3.0)
        a = ease((t - 3.4) / 0.4)
        text(ctx, "$5 × 365 days × 30 years", W / 2, 700, 48, WHITE, bold=False, alpha=a)
        counter(ctx, t, 4.2, 2.2, SAVED, 900, 130, WHITE)
        caption(ctx, t, "Not bad. But watch this.", 6.6, 8.0, YELLOW)
    elif t < 16.0:
        title(ctx, t, "Invested at 7% a year", "COMPOUNDING", TEAL, 8.0)
        counter(ctx, t, 8.6, 5.0, INVESTED, 720, 130, TEAL)
        chart(ctx, t, 8.6)
        caption(ctx, t, "Same $5 a day", 9.0, 11.5, WHITE)
        caption(ctx, t, "Growth does the heavy lifting", 11.5, 16.0, TEAL)
    elif t < 21.0:
        title(ctx, t, "Where it came", "FROM", TEAL, 16.0)
        for i, (st, label, v, col) in enumerate([(16.5, "You put in", SAVED, WHITE),
                                                (17.8, "Growth added", GROWTH, TEAL)]):
            a = ease((t - st) / 0.4)
            y = 760 + i * 300
            text(ctx, label, W / 2, y, 52, MUTED, bold=False, alpha=a)
            text(ctx, dollars(v), W / 2, y + 120, 110, col, alpha=a, scale=pop((t - st) / 0.5))
        a = ease((t - 19.2) / 0.4)
        text(ctx, "Assumes $152/month, 7% a year compounded monthly", W / 2, 1420, 32, MUTED, bold=False, alpha=a)
        text(ctx, "Returns aren't guaranteed and can be negative", W / 2, 1470, 32, MUTED, bold=False, alpha=a)
    else:
        a = ease((t - 21.0) / 0.4)
        text(ctx, "General information only,", W / 2, 640, 40, MUTED, bold=False, alpha=a)
        text(ctx, "not financial advice", W / 2, 700, 40, MUTED, bold=False, alpha=a)
        text(ctx, "Follow for", W / 2, 930, 86, WHITE, alpha=a, scale=pop((t - 21.2) / 0.5))
        text(ctx, "daily money", W / 2, 1050, 96, TEAL, alpha=a, scale=pop((t - 21.4) / 0.5))
        text(ctx, "maths", W / 2, 1170, 86, WHITE, alpha=a, scale=pop((t - 21.6) / 0.5))
        caption(ctx, t, "Save this for later", 22.4, 25.1, YELLOW)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        ticks = [4.2 + 0.1 * i for i in range(22)] + [8.6 + 0.2 * i for i in range(25)]
        make_audio(out + ".wav", DUR, clicks=ticks, whooshes=[0.0, 3.0, 8.0, 16.0, 21.0],
                   pops=[6.6, 16.5, 17.8, 21.2], dings=[(6.4, 1319), (13.6, 1568), (18.0, 1760)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
