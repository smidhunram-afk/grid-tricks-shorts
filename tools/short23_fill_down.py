import sys
from gt_engine import *
from gt_sheet import *

DUR = 25.5
Y0 = 650
DATA = [("Amy", 38, 32.50), ("Ben", 24, 28.00), ("Chloe", 40, 35.25), ("Dev", 16, 30.00), ("Ella", 32, 29.75)]
PAY = [f"{h * r:,.2f}" for _, h, r in DATA]
assert PAY == ["1,235.00", "672.00", "1,410.00", "480.00", "952.00"]
CW = [220, 170, 180, 250]          # A Name, B Hours, C Rate, D Pay (=B*C)
X0 = (W - RN - sum(CW)) / 2
R, L = "right", "left"


def grid(ctx, filled, active=None, fx=None, alpha=1.0, hot=False):
    """filled(i) -> True when D(i+2) shows its result."""
    rows = [[("Name", INK, L, True), ("Hours", INK, R, True), ("Rate", INK, R, True), ("Pay", INK, R, True)]]
    for i, ((n, h, r), v) in enumerate(zip(DATA, PAY)):
        rows.append([(n, INK, L, False), (str(h), INK, R, False), (f"{r:.2f}", INK, R, False),
                     (v, GOOD if hot and i else INK, R, True) if filled(i) else None])
    if fx is not None:
        fx_bar(ctx, X0, Y0, RN + sum(CW), fx)
    return sheet(ctx, X0, Y0, CW, rows, active=active, alpha=alpha)


def handle(ctx, xs, y):
    """Fill handle: small square at the bottom-right corner of the selection."""
    x = xs[4]
    ctx.set_source_rgb(*WHITE)
    ctx.rectangle(x - 12, y - 12, 24, 24)
    ctx.fill()
    ctx.set_source_rgb(*SELB)
    ctx.rectangle(x - 8, y - 8, 16, 16)
    ctx.fill()


def plus(ctx, x, y, a=1.0):
    """Thin black cross cursor used when dragging the fill handle."""
    for col, lw in ((WHITE, 14), (INK, 6)):
        ctx.set_source_rgba(*col, a)
        ctx.set_line_width(lw)
        ctx.move_to(x - 30, y); ctx.line_to(x + 30, y)
        ctx.move_to(x, y - 30); ctx.line_to(x, y + 30)
        ctx.stroke()


def fx_for(row):
    return [(f"=B{row}*C{row}", INK)]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Fill a formula down", "IN 1 SECOND", YELLOW, 0.0)
        grid(ctx, lambda i: i == 0 or t >= 1.4 + 0.08 * i, active=(3, 2, 3, 6), fx=fx_for(2),
             alpha=0.45 + 0.55 * ease(t / 0.5), hot=True)
        caption(ctx, t, "No dragging needed", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Dragging the corner?", "SLOW", RED, 3.0)
        k = clamp((t - 4.6) / 3.0)                 # slow drag from row 2 to row 6
        yb = Y0 + RH * 3 + k * RH * 4
        done = lambda i: i == 0 or yb >= Y0 + RH * (i + 3) - 4
        xs = grid(ctx, done, active=(3, 2, 3, 2), fx=fx_for(2))
        if k > 0:
            ctx.set_source_rgb(*GHOST)
            ctx.set_line_width(4)
            ctx.set_dash([12, 8])
            ctx.rectangle(xs[3], Y0 + RH * 2, CW[3], yb - Y0 - RH * 2)
            ctx.stroke()
            ctx.set_dash([])
        handle(ctx, xs, Y0 + RH * 3)
        if t >= 3.9:
            plus(ctx, xs[4], yb, clamp((t - 3.9) / 0.2))
        caption(ctx, t, "Grab the tiny corner square...", 3.4, 5.6, WHITE)
        caption(ctx, t, "...and drag. Slow on long lists", 5.6, 8.0, RED)
    elif t < 16.5:
        title(ctx, t, "Select, then press", "CTRL+D", TEAL, 8.0)
        sel = t >= 9.2
        on = t >= 11.4
        if t < 13.6:
            act = (3, 2, 3, 6) if sel else (3, 2, 3, 2)
            grid(ctx, lambda i: i == 0 or (on and t >= 11.4 + 0.08 * i), active=act, fx=fx_for(2), hot=True)
        else:
            grid(ctx, lambda i: True, active=(3, 6, 3, 6), fx=fx_for(6), hot=True)
        if 10.3 <= t < 12.4:
            keycaps(ctx, t, ["Ctrl", "D"], 10.3, y=1410)
        caption(ctx, t, "Select the formula + cells below", 8.5, 10.3, WHITE)
        caption(ctx, t, "Press Ctrl+D", 10.3, 11.6, YELLOW)
        caption(ctx, t, "The top cell copies down", 11.6, 13.6, TEAL)
        caption(ctx, t, "Each row uses its own cells", 13.6, 16.5, WHITE)
    elif t < 21.5:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.5)
        grid(ctx, lambda i: True)
        benefits(ctx, t, [(17.0, "No more dragging"), (18.3, "Copies values too"),
                          (19.6, "Ctrl+R fills right")], 16.5)
    else:
        outro(ctx, t, 21.5, "Works in every version of Excel", "Mac: Cmd+D")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[3.95, 9.2, 10.4, 10.5],
                   whooshes=[0.0, 1.4, 3.0, 4.6, 8.0, 13.6, 16.5, 21.5],
                   pops=[9.2, 11.4, 21.7],
                   dings=[(11.7, 1319), (13.7, 1175), (17.0, 1047), (18.3, 1319), (19.6, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
