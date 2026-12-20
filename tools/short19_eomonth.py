import sys
from datetime import date, timedelta
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 70, 650, 92
COLW = [60, 280, 300, 300]  # row#, A Date, B Month end, C Next month end
DATES = [date(2027, 1, 14), date(2027, 2, 9), date(2027, 4, 22), date(2027, 8, 5), date(2028, 2, 10)]
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def eomonth(d, m):
    k = d.year * 12 + d.month - 1 + m + 1          # first day of the month after the target
    return date(k // 12, k % 12 + 1, 1) - timedelta(days=1)


def serial(d):
    return (d - date(1899, 12, 30)).days           # Excel 1900 date system (dates after Feb 1900)


def fmt(d):
    return f"{d.day}-{MON[d.month - 1]}-{d.year % 100:02d}"   # what Ctrl+Shift+# shows


END0 = [eomonth(d, 0) for d in DATES]
END1 = [eomonth(d, 1) for d in DATES]
assert [e.day for e in END0] == [31, 28, 30, 31, 29]
NROWS = 1 + len(DATES)
GOOD = (0.05, 0.45, 0.25)
DRED = (0.80, 0.10, 0.12)
SELB = (0.10, 0.55, 0.30)
T_NUM, T_FMT, T_FILL, T_NEXT = 10.0, 11.5, 12.2, 14.0


def cx(i):
    return X0 + sum(COLW[:i])


def rowy(r):
    return Y0 + RH * r


def fx_bar(ctx, segs):
    fy = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, sum(COLW), 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 20, fy + 47, 28, MUTED, align="left")
    x = X0 + 76
    for s, col in segs:
        x += text(ctx, s, x, fy + 50, 40, col, align="left", mono=True)


def sheet(ctx, t, colb=None, colc=None, active=None, alpha=1.0):
    """colb/colc: function row index -> (text, colour, pop progress) or None."""
    ctx.push_group()
    tw = sum(COLW)
    h = RH * (NROWS + 1)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, h, 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], h)
    ctx.fill()
    for i, L in enumerate("ABC"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 57, 30, MUTED)
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, NROWS + 1):
        ctx.move_to(X0, rowy(r))
        ctx.line_to(X0 + tw, rowy(r))
    for c in range(1, 4):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + h)
    ctx.stroke()
    for r in range(1, NROWS + 1):
        text(ctx, str(r), X0 + COLW[0] / 2, rowy(r) + 57, 28, MUTED)
    heads = ["Date", "Month end"] + (["Next month"] if colc else [])
    for c, s in enumerate(heads):
        text(ctx, s, cx(c + 2) - 20, rowy(1) + 57, 33, INK, align="right")
    for i, d in enumerate(DATES):
        y = rowy(2 + i) + 58
        text(ctx, fmt(d), cx(2) - 20, y, 35, INK, bold=False, align="right")
        for c, fn in ((3, colb), (4, colc)):
            v = fn(i) if fn else None
            if v:
                s, col, k = v
                text(ctx, s, cx(c) - 20, y, 35, col, align="right", scale=pop(k) if k < 1 else 1)
    if active is not None:
        ctx.set_source_rgb(*SELB)
        ctx.set_line_width(6)
        ctx.rectangle(cx(active[0]), rowy(active[1]), COLW[active[0]], RH)
        ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def falling(vals, t, start, step=0.14):
    def fn(i):
        k = (t - start - step * i) / 0.3
        return (fmt(vals[i]), GOOD, clamp(k)) if k > 0 else None
    return fn


def typed(word, t, start, dur):
    return word[:int(clamp((t - start) / dur) * len(word))]


GUESS = ["31?", "28?", "31?", "30?", "28?"]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Month-end dates", "IN 1 FORMULA", YELLOW, 0.0)
        sheet(ctx, t, colb=falling(END0, t, 0.9), alpha=0.45 + 0.55 * ease(t / 0.5))
        caption(ctx, t, "It even knows leap years", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still guessing", "30 OR 31?", RED, 3.0)
        n = int(clamp((t - 3.5) / 3.0) * len(GUESS) + 1e-6)
        sheet(ctx, t, colb=lambda i: (GUESS[i], DRED, 1) if i < n else None, active=(2, 2 + min(n, len(GUESS) - 1)))
        caption(ctx, t, "Typing each one by hand", 3.4, 5.8, WHITE)
        caption(ctx, t, "Slow, and easy to get wrong", 5.8, 8.0, RED)
    elif t < 15.5:
        title(ctx, t, "Let Excel do it", "EOMONTH", TEAL, 8.0)
        if t < T_NEXT:
            fx_bar(ctx, [(typed("=EOMONTH(A2,0)", t, 8.5, 1.2), INK)])

            def colb(i):
                if i == 0:
                    if t < T_NUM:
                        return None
                    if t < T_FMT:
                        return (str(serial(END0[0])), DRED, clamp((t - T_NUM) / 0.3))
                    return (fmt(END0[0]), GOOD, clamp((t - T_FMT) / 0.3))
                return falling(END0, t, T_FILL)(i)
            sheet(ctx, t, colb=colb, active=(2, 2))
            if 10.8 <= t < 12.5:
                keycaps(ctx, t, ["Ctrl", "Shift", "#"], 10.8)
        else:
            fx_bar(ctx, [("=EOMONTH(A2,", INK), ("1", BLUE), (")", INK)])
            sheet(ctx, t, colb=falling(END0, 99, 0), colc=falling(END1, t, T_NEXT + 0.2, 0.1), active=(3, 2))
        caption(ctx, t, "0 means this month", 8.4, 10.1, WHITE)
        caption(ctx, t, "See a number? Make it a date", 10.1, 12.3, YELLOW)
        caption(ctx, t, "Copy it down", 12.3, T_NEXT, WHITE)
        caption(ctx, t, "1 = end of next month", T_NEXT, 15.5, TEAL)
    elif t < 21.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.5)
        sheet(ctx, t, colb=falling(END0, 99, 0), colc=falling(END1, 99, 0))
        benefits(ctx, t, [(16.1, "Always the right last day"), (17.5, "Handles leap years"),
                          (18.9, "Use -1 for last month")], 15.5)
    else:
        outro(ctx, t, 21.0, "Works in Excel 2007 and later", "and Google Sheets")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[3.6 + 0.6 * i for i in range(5)] + [8.5 + 0.086 * i for i in range(14)] + [11.15, 11.22, 11.3],
                   whooshes=[0.0, 3.0, 8.0, 15.5, 21.0],
                   pops=[0.9, 3.4, 5.8, T_NUM, 12.3, T_NEXT, 21.2],
                   dings=[(T_FMT, 1047), (T_FILL + 0.14, 1319), (T_NEXT + 0.2, 1568),
                          (16.1, 1047), (17.5, 1319), (18.9, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
