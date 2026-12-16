import sys
import datetime as dt
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 80, 600, 72
COLW = [70, 340, 510]  # row#, Date (A), Delivery (B)
TODAY = dt.date(2026, 12, 18)  # demo date, shown in Australian short date format


def d(x):
    return f"{x.day:02d}/{x.month:02d}/{x.year}"


ITEMS = ["Paper", "Toner", "Coffee", "Labels", "Chairs", "Cables"]
DATES = [d(TODAY - dt.timedelta(days=k)) for k in (6, 5, 3, 2, 1)]  # rows 2-6 already logged
NEW_ROW = len(DATES)  # index of the row being filled (row 7)
TODAY_S = d(TODAY)
NOW_S = "9:41 AM"


def cx(i):
    return X0 + sum(COLW[:i])


def sheet(ctx, t, new_date="", fx_text="", flash=None, entered=False, alpha=1.0):
    ctx.push_group()
    tw = sum(COLW)
    fy = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, tw, 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 24, fy + 48, 30, MUTED, align="left")
    text(ctx, fx_text, X0 + 80, fy + 48, 30, INK, align="left", mono=True)
    nrows = 1 + len(ITEMS)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, RH * (nrows + 1), 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], RH * (nrows + 1))
    ctx.fill()
    for i, L in enumerate("AB"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 47, 28, MUTED)
    hy = Y0 + RH
    ay = hy + RH * (NEW_ROW + 1)
    if flash is not None and t >= flash:
        k = clamp((t - flash) / 0.5)
        ctx.set_source_rgba(*GREEN, 0.35 * (1 - k))
        ctx.rectangle(cx(1), ay, COLW[1], RH)
        ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, nrows + 1):
        ctx.move_to(X0, Y0 + RH * r)
        ctx.line_to(X0 + tw, Y0 + RH * r)
    for c in range(1, 3):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + RH * (nrows + 1))
    ctx.stroke()
    for r in range(nrows):
        text(ctx, str(r + 1), X0 + COLW[0] / 2, hy + RH * r + 47, 26, MUTED)
    text(ctx, "Date", cx(1) + 20, hy + 47, 28, INK, align="left")
    text(ctx, "Delivery", cx(2) + 20, hy + 47, 28, INK, align="left")
    for r, item in enumerate(ITEMS):
        y = hy + RH * (r + 1) + 47
        if r < len(DATES):
            text(ctx, DATES[r], cx(2) - 20, y, 28, INK, bold=False, align="right")
        if r <= NEW_ROW:
            text(ctx, item, cx(2) + 20, y, 28, INK, bold=False, align="left")
    if new_date:
        sc = pop(clamp((t - flash) / 0.4)) if flash is not None and t >= flash else 1.0
        if entered:
            text(ctx, new_date, cx(2) - 20, ay + 47, 28, INK, bold=False, align="right", scale=sc)
        else:
            text(ctx, new_date, cx(1) + 20, ay + 47, 28, INK, bold=False, align="left", scale=sc)
    ctx.set_source_rgb(0.10, 0.55, 0.30)
    ctx.set_line_width(5)
    ctx.rectangle(cx(1), ay, COLW[1], RH)
    ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def typed(word, t, start, dur):
    n = int(clamp((t - start) / dur) * len(word))
    return word[:n]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Today's date", "IN 1 SECOND", YELLOW, 0.0)
        sheet(ctx, t, alpha=ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "Two keys. No typing.", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still typing", "THE DATE?", RED, 3.0)
        w = typed(TODAY_S, t, 3.6, 2.4)
        sheet(ctx, t, new_date=w, fx_text=w)
        caption(ctx, t, "Check the calendar, type it...", 3.8, 6.2, WHITE)
        caption(ctx, t, "...every single row", 6.2, 8.0, RED)
    elif t < 15.0:
        title(ctx, t, "Just press", "CTRL + ;", TEAL, 8.0)
        if t < 9.6:
            sheet(ctx, t)
            keycaps(ctx, t, ["Ctrl", ";"], 8.6, y=1290)
        else:
            sheet(ctx, t, new_date=TODAY_S, fx_text=TODAY_S, flash=9.6, entered=t >= 12.8)
            if 12.2 <= t < 12.9:
                keycaps(ctx, t, ["Enter"], 12.2, y=1290)
        caption(ctx, t, "Today's date drops in", 9.6, 12.2, TEAL)
        caption(ctx, t, "Press Enter. Done.", 12.2, 15.0, YELLOW)
    elif t < 20.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.0)
        sheet(ctx, t, new_date=TODAY_S, fx_text=TODAY_S, flash=0.0, entered=True)
        benefits(ctx, t, [(15.6, "Date stays fixed"), (16.9, "Great for logs & timesheets"),
                          (18.2, "Ctrl+Shift+; for the time")], 15.0)
    else:
        outro(ctx, t, 20.0, "Works in Excel for Windows", "(all versions)")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[3.6 + 0.24 * i for i in range(10)] + [8.95, 9.0, 12.55],
                   whooshes=[0.0, 3.0, 8.0, 15.0, 20.0],
                   pops=[3.8, 6.2, 12.2, 20.2],
                   dings=[(9.6, 1319), (15.6, 1047), (16.9, 1319), (18.2, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
