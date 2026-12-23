import sys
from gt_engine import *
from gt_sheet import *

DUR = 25.5
Y0 = 560
DATA = [("Mon", 120), ("Tue", 85), ("Wed", 240), ("Thu", 60), ("Fri", 150)]
TOTAL = sum(v for _, v in DATA)
assert TOTAL == 655
CW = [300, 300]                    # A Day, B Sales
X0 = (W - RN - sum(CW)) / 2
R, L = "right", "left"
TRI = (0.10, 0.55, 0.25)           # Excel's little green error triangle


def grid(ctx, fixed, active=None, alpha=1.0, total_col=INK, fx="=SUM(B2:B6)", total=None):
    """fixed: numbers are real numbers (right aligned, SUM works). Otherwise text (left aligned, green triangles)."""
    rows = [[("Day", INK, L, True), ("Sales", INK, R, True)]]
    for d, v in DATA:
        rows.append([(d, INK, L, False), (str(v), INK, R if fixed else L, False)])
    rows.append([("Total", INK, L, True), (str(total if total is not None else (TOTAL if fixed else 0)), total_col, R, True)])
    fx_bar(ctx, X0, Y0, RN + sum(CW), [(fx, INK)])
    xs = sheet(ctx, X0, Y0, CW, rows, active=active, alpha=alpha)
    if not fixed:
        for r in range(2, 7):
            y = Y0 + RH * r
            ctx.set_source_rgba(*TRI, alpha)
            ctx.move_to(xs[1] + 3, y + 3)
            ctx.line_to(xs[1] + 21, y + 3)
            ctx.line_to(xs[1] + 3, y + 21)
            ctx.close_path()
            ctx.fill()
    return xs


def warn_icon(ctx, x, y, a=1.0):
    """Yellow diamond with '!' that Excel shows next to the selection."""
    ctx.set_source_rgba(*WHITE, a)
    rrect(ctx, x, y, 84, 84, 10)
    ctx.fill()
    ctx.set_source_rgba(1.0, 0.78, 0.10, a)
    cx, cy = x + 42, y + 42
    ctx.move_to(cx, cy - 30); ctx.line_to(cx + 30, cy); ctx.line_to(cx, cy + 30); ctx.line_to(cx - 30, cy)
    ctx.close_path()
    ctx.fill()
    text(ctx, "!", cx, cy + 14, 38, INK, alpha=a)


def menu(ctx, x, y, hot, a=1.0):
    items = ["Number Stored as Text", "Convert to Number", "Help on this Error", "Ignore Error"]
    w, h = 560, 84
    ctx.set_source_rgba(0, 0, 0, 0.35 * a)
    rrect(ctx, x + 8, y + 10, w, h * len(items), 14)
    ctx.fill()
    ctx.set_source_rgba(*WHITE, a)
    rrect(ctx, x, y, w, h * len(items), 14)
    ctx.fill()
    for i, s in enumerate(items):
        if i == 1 and hot:
            ctx.set_source_rgba(0.78, 0.92, 0.84, a)
            ctx.rectangle(x + 6, y + h * i + 4, w - 12, h - 8)
            ctx.fill()
        text(ctx, s, x + 30, y + h * i + 55, 34, MUTED if i == 0 else INK, bold=(i == 1), align="left", alpha=a)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "SUM showing 0?", "FIX IT FAST", YELLOW, 0.0)
        grid(ctx, t >= 1.7, active=(1, 7, 1, 7), alpha=0.45 + 0.55 * ease(t / 0.5),
             total_col=GOOD if t >= 1.7 else DRED)
        caption(ctx, t, "The numbers are stored as text", 0.6, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Retyping every number?", "SLOW", RED, 3.0)
        k = int(clamp((t - 4.2) / 3.0) * 3)       # retyped 0..3 of 5 cells, still not done
        rows_fixed = k
        xs = grid(ctx, False, active=(1, 2 + min(k, 4), 1, 2 + min(k, 4)), total_col=DRED, fx=str(DATA[min(k, 4)][1]),
                  total=sum(v for _, v in DATA[:rows_fixed]))
        # cover the already retyped cells: show them right aligned, triangle gone
        for i in range(rows_fixed):
            y = Y0 + RH * (2 + i)
            ctx.set_source_rgb(*WHITE)
            ctx.rectangle(xs[1] + 3, y + 3, CW[1] - 6, RH - 6)
            ctx.fill()
            text(ctx, str(DATA[i][1]), xs[2] - 18, y + 58, 36, INK, bold=False, align="right")
        caption(ctx, t, "Notice the numbers sit on the left", 3.4, 5.6, WHITE)
        caption(ctx, t, "Retyping each one takes forever", 5.6, 8.0, RED)
    elif t < 16.5:
        title(ctx, t, "Convert to", "NUMBER", TEAL, 8.0)
        sel = (1, 2, 1, 6) if t >= 8.6 else (1, 2, 1, 2)
        fixed = t >= 12.6
        xs = grid(ctx, fixed, active=sel, total_col=GOOD if fixed else DRED, fx=str(DATA[0][1]))
        if not fixed:
            ix, iy = xs[2] + 16, Y0 + RH * 2 + 4
            if t >= 9.6:
                warn_icon(ctx, ix, iy, ease((t - 9.6) / 0.3))
            if t >= 10.8:
                menu(ctx, ix + 84 - 560, iy + 96, t >= 11.6, ease((t - 10.8) / 0.25))
        caption(ctx, t, "Select the numbers", 8.4, 9.6, WHITE)
        caption(ctx, t, "Click the yellow warning icon", 9.6, 10.8, YELLOW)
        caption(ctx, t, "Choose Convert to Number", 10.8, 12.6, YELLOW)
        caption(ctx, t, f"Total is back: {TOTAL}", 12.6, 16.5, TEAL)
    elif t < 21.5:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.5)
        grid(ctx, True, active=(1, 7, 1, 7), total_col=GOOD)
        benefits(ctx, t, [(17.0, "SUM works again"), (18.3, "Lookups match again"),
                          (19.6, "Fixes a whole column")], 16.5)
    else:
        outro(ctx, t, 21.5, "Works in Excel for Windows and Mac", "")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.6, 9.7, 11.7],
                   whooshes=[0.0, 3.0, 8.0, 16.5, 21.5],
                   pops=[1.7, 9.6, 10.8, 12.6, 21.7],
                   dings=[(1.8, 1175), (12.7, 1319), (17.0, 1047), (18.3, 1319), (19.6, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
