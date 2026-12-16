import sys
import datetime as dt
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 80, 560, 70
COLW = [70, 300, 300, 250]  # row#, Invoice (A), Due date (B), Status (C)
TODAY = dt.date(2026, 12, 18)  # demo "today", Australian date format
ROWS = [("INV-101", dt.date(2026, 12, 2), "Paid"), ("INV-102", dt.date(2026, 12, 10), "Unpaid"),
        ("INV-103", dt.date(2026, 12, 15), "Paid"), ("INV-104", dt.date(2026, 12, 16), "Unpaid"),
        ("INV-105", dt.date(2026, 12, 22), "Unpaid"), ("INV-106", dt.date(2027, 1, 5), "Unpaid"),
        ("INV-107", dt.date(2026, 12, 12), "Unpaid")]
LAST = 1 + len(ROWS)
RULE = '=AND($B2<TODAY(),$C2<>"Paid")'
OVERDUE = [i for i, (_, due, st) in enumerate(ROWS) if due < TODAY and st != "Paid"]  # same test as RULE
LRED = (1.0, 0.78, 0.81)   # light red fill
DRED = (0.61, 0.0, 0.02)   # dark red text
SELB = (0.30, 0.55, 0.98)


def d(x):
    return f"{x.day:02d}/{x.month:02d}/{x.year}"


def cx(i):
    return X0 + sum(COLW[:i])


def rowy(r):
    return Y0 + RH * r


def sheet(ctx, t, scan=None, sel=0.0, red=None, alpha=1.0):
    ctx.push_group()
    tw = sum(COLW)
    nrows = 1 + len(ROWS)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, RH * (nrows + 1), 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], RH * (nrows + 1))
    ctx.fill()
    for i, L in enumerate("ABC"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 46, 28, MUTED)
    if sel > 0:
        ctx.set_source_rgba(*SELB, 0.12 * sel)
        ctx.rectangle(cx(1), rowy(2), tw - COLW[0], RH * len(ROWS))
        ctx.fill()
    reds = {}
    if red is not None and t >= red:
        for j, i in enumerate(OVERDUE):
            k = clamp((t - red - j * 0.2) / 0.3)
            if k > 0:
                reds[i] = k
                ctx.set_source_rgba(*LRED, k)
                ctx.rectangle(cx(1), rowy(i + 2), tw - COLW[0], RH)
                ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, nrows + 1):
        ctx.move_to(X0, rowy(r))
        ctx.line_to(X0 + tw, rowy(r))
    for c in range(1, 4):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + RH * (nrows + 1))
    ctx.stroke()
    for r in range(1, nrows + 1):
        text(ctx, str(r), X0 + COLW[0] / 2, rowy(r) + 46, 26, MUTED)
    text(ctx, "Invoice", cx(1) + 20, rowy(1) + 46, 28, INK, align="left")
    text(ctx, "Due date", cx(3) - 20, rowy(1) + 46, 28, INK, align="right")
    text(ctx, "Status", cx(3) + 20, rowy(1) + 46, 28, INK, align="left")
    for i, (inv, due, st) in enumerate(ROWS):
        y = rowy(i + 2) + 46
        k = reds.get(i, 0)
        col = tuple(INK[c] + (DRED[c] - INK[c]) * k for c in range(3))
        sc = pop(k) if k < 1 else 1.0
        text(ctx, inv, cx(1) + 20, y, 28, col, bold=False, align="left", scale=sc)
        text(ctx, d(due), cx(3) - 20, y, 28, col, bold=False, align="right", scale=sc)
        text(ctx, st, cx(3) + 20, y, 28, col, bold=False, align="left", scale=sc)
    if scan is not None:
        ctx.set_source_rgb(*RED)
        ctx.set_line_width(5)
        ctx.rectangle(cx(1), rowy(scan + 2), tw - COLW[0], RH)
        ctx.stroke()
    if sel > 0:
        ctx.set_source_rgba(*SELB, sel)
        ctx.set_line_width(4)
        ctx.rectangle(cx(1), rowy(2), tw - COLW[0], RH * len(ROWS))
        ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def rule_card(ctx, t, start, typed_rule, fmt=0.0):
    a = ease((t - start) / 0.3)
    if a <= 0:
        return
    tw = sum(COLW)
    y = rowy(len(ROWS) + 2) + 24
    ctx.set_source_rgba(1, 1, 1, 0.10 * a)
    rrect(ctx, X0, y, tw, 250, 20)
    ctx.fill()
    text(ctx, "Home > Conditional Formatting > New Rule", X0 + 30, y + 52, 30, WHITE, alpha=a, align="left")
    text(ctx, "Use a formula to determine which cells...", X0 + 30, y + 98, 28, MUTED, bold=False, alpha=a,
         align="left")
    ctx.set_source_rgba(1, 1, 1, a)
    rrect(ctx, X0 + 24, y + 122, tw - 48, 64, 10)
    ctx.fill()
    text(ctx, typed_rule, X0 + 44, y + 165, 28, INK, bold=False, alpha=a, align="left", mono=True)
    if fmt > 0:
        k = ease(fmt)
        text(ctx, "Format:", X0 + 30, y + 228, 30, WHITE, alpha=k, align="left")
        ctx.set_source_rgba(*LRED, k)
        rrect(ctx, X0 + 170, y + 198, 240, 42, 8)
        ctx.fill()
        text(ctx, "Red fill", X0 + 290, y + 228, 28, DRED, alpha=k, scale=pop(fmt))


def typed(word, t, start, dur):
    n = int(clamp((t - start) / dur) * len(word))
    return word[:n]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Overdue invoices", "TURN RED", YELLOW, 0.0)
        sheet(ctx, t, red=0.0, alpha=ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "Automatically. Every day.", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still checking", "BY EYE?", RED, 3.0)
        scan = int(clamp((t - 3.6) / 3.2) * (len(ROWS) - 0.001))
        sheet(ctx, t, scan=scan)
        caption(ctx, t, f"Today is {d(TODAY)}...", 3.8, 6.0, WHITE)
        caption(ctx, t, "...which ones are late?", 6.0, 8.0, RED)
    elif t < 15.0:
        title(ctx, t, "Use", "A FORMULA RULE", TEAL, 8.0)
        sheet(ctx, t, sel=ease((t - 8.3) / 0.4), red=12.4)
        rule_card(ctx, t, 8.8, typed(RULE, t, 9.6, 1.8), fmt=clamp((t - 11.6) / 0.5) if t >= 11.6 else 0)
        caption(ctx, t, "Select the rows first", 8.3, 9.6, WHITE)
        caption(ctx, t, "Past due AND not paid", 9.6, 12.4, WHITE)
        caption(ctx, t, "Late ones light up", 12.4, 15.0, RED)
    elif t < 20.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.0)
        sheet(ctx, t, red=0.0)
        benefits(ctx, t, [(15.6, "Checks the date daily"), (16.9, "Paid ones stay clear"),
                          (18.2, "Use it on any due date")], 15.0)
    else:
        outro(ctx, t, 20.0, "Works in Excel 2007 and later", None)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[3.6 + 3.2 * i / len(ROWS) for i in range(len(ROWS))]
                   + [9.6 + 0.1 * i for i in range(18)],
                   whooshes=[0.0, 3.0, 8.0, 15.0, 20.0],
                   pops=[3.8, 6.0, 8.8, 11.6, 20.2],
                   dings=[(12.4 + 0.2 * j, 1047 * 2 ** (j * 2 / 12)) for j in range(len(OVERDUE))]
                   + [(15.6, 1047), (16.9, 1319), (18.2, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
