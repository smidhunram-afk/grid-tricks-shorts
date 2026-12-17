import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 100, 640, 72
COLW = [60, 300, 260, 260]  # row#, A, B, C
RATE = 0.10                 # B1: GST rate (10%)
ITEMS = [("Desk", 250.00), ("Chair", 120.00), ("Lamp", 45.00), ("Monitor", 300.00), ("Mouse", 30.00)]
FIRST = 4                   # data starts in row 4 (row 3 = headers, row 2 blank)
NROWS = FIRST - 1 + len(ITEMS)
SELB = (0.10, 0.55, 0.30)
DRED = (0.80, 0.10, 0.12)


def cell_b(r):
    """Value in column B for sheet row r, like Excel would see it."""
    if r == 1:
        return RATE
    if r == 2:
        return None          # blank -> counts as 0
    if r == 3:
        return "Price"       # text -> #VALUE! when multiplied
    return ITEMS[r - FIRST][1]


def wrong(r):
    """Result of =B{r}*B{r-3}: =B4*B1 copied down without $."""
    a, b = cell_b(r), cell_b(r - 3)
    if isinstance(b, str):
        return "#VALUE!"
    return money(a * (b or 0))


def right(r):
    return money(cell_b(r) * RATE)  # =B{r}*$B$1


def money(v):
    return f"{v:,.2f}"


def cx(i):
    return X0 + sum(COLW[:i])


def rowy(r):
    return Y0 + RH * r


def fx_bar(ctx, segs):
    tw = sum(COLW)
    fy = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, tw, 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 24, fy + 48, 30, MUTED, align="left")
    x = X0 + 80
    for s, col in segs:
        x += text(ctx, s, x, fy + 48, 30, col, align="left", mono=True)


def sheet(ctx, t, fill=None, fixed=False, active=FIRST, bad=None, alpha=1.0):
    """fill: time the C formula is copied down (None = only C4). fixed: $B$1 version."""
    ctx.push_group()
    tw = sum(COLW)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, RH * (NROWS + 1), 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], RH * (NROWS + 1))
    ctx.fill()
    for i, L in enumerate("ABC"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 47, 28, MUTED)
    # B1 rate cell highlight
    ctx.set_source_rgba(*YELLOW, 0.35)
    ctx.rectangle(cx(2), rowy(1), COLW[2], RH)
    ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, NROWS + 1):
        ctx.move_to(X0, rowy(r))
        ctx.line_to(X0 + tw, rowy(r))
    for c in range(1, 4):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + RH * (NROWS + 1))
    ctx.stroke()
    for r in range(1, NROWS + 1):
        text(ctx, str(r), X0 + COLW[0] / 2, rowy(r) + 47, 26, MUTED)
    text(ctx, "GST rate", cx(1) + 20, rowy(1) + 47, 28, INK, align="left")
    text(ctx, f"{RATE:.0%}", cx(3) - 20, rowy(1) + 47, 28, INK, align="right")
    text(ctx, "Item", cx(1) + 20, rowy(3) + 47, 28, INK, align="left")
    text(ctx, "Price", cx(3) - 20, rowy(3) + 47, 28, INK, align="right")
    text(ctx, "GST", cx(4) - 20, rowy(3) + 47, 28, INK, align="right")
    for i, (name, p) in enumerate(ITEMS):
        r = FIRST + i
        y = rowy(r) + 47
        text(ctx, name, cx(1) + 20, y, 28, INK, bold=False, align="left")
        text(ctx, money(p), cx(3) - 20, y, 28, INK, bold=False, align="right")
        if i == 0:
            k = 1.0
        elif fill is None:
            k = 0.0
        else:
            k = clamp((t - fill - 0.18 * (i - 1)) / 0.3)
        if k > 0:
            v = right(r) if fixed else wrong(r)
            ok = fixed or v == right(r)
            col = (0.05, 0.45, 0.25) if ok else DRED
            if not ok:
                ctx.set_source_rgba(1.0, 0.85, 0.86, k)
                ctx.rectangle(cx(3), rowy(r), COLW[3], RH)
                ctx.fill()
            text(ctx, v, cx(4) - 20, y, 28, col, align="right", alpha=ease(k), scale=pop(k) if k < 1 else 1.0)
    ctx.set_source_rgb(*(RED if bad else SELB))
    ctx.set_line_width(5)
    ctx.rectangle(cx(3), rowy(active), COLW[3], RH)
    ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Copied a formula", "GOT JUNK?", YELLOW, 0.0)
        sheet(ctx, t, fill=-5, alpha=ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "One key fixes it", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Copy it down", "IT BREAKS", RED, 3.0)
        if t < 5.6:
            fx_bar(ctx, [("=B4*B1", INK)])
            sheet(ctx, t, fill=3.8)
        else:
            fx_bar(ctx, [("=B7*", INK), ("B4", DRED)])
            sheet(ctx, t, fill=3.8, active=7, bad=True)
        caption(ctx, t, "C4 is right. The rest?", 3.6, 5.6, WHITE)
        caption(ctx, t, "B1 slid down to B4", 5.6, 8.0, RED)
    elif t < 15.0:
        title(ctx, t, "The fix", "PRESS F4", TEAL, 8.0)
        if t < 9.4:
            fx_bar(ctx, [("=B4*B1", INK), ("|", BLUE)])
        elif t < 13.0:
            fx_bar(ctx, [("=B4*", INK), ("$", RED), ("B", INK), ("$", RED), ("1", INK)])
        else:
            fx_bar(ctx, [("=B8*", INK), ("$", RED), ("B", INK), ("$", RED), ("1", INK)])
        sheet(ctx, t, fill=11.0, fixed=True, active=8 if t >= 13.0 else FIRST)
        if t < 11.0:
            keycaps(ctx, t, ["F4"], 8.7, y=1340)
        caption(ctx, t, "Cursor on B1, press F4", 8.4, 9.6, WHITE)
        caption(ctx, t, "$ locks it in place", 9.6, 11.0, TEAL)
        caption(ctx, t, "Copy down again...", 11.0, 13.0, WHITE)
        caption(ctx, t, "Every row uses B1", 13.0, 15.0, TEAL)
    elif t < 21.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.0)
        fx_bar(ctx, [("=B4*", INK), ("$", RED), ("B", INK), ("$", RED), ("1", INK)])
        sheet(ctx, t, fill=0.0, fixed=True)
        benefits(ctx, t, [(15.6, "Copy formulas safely"), (17.0, "No typing $ by hand"),
                          (18.4, "Press again to cycle")], 15.0)
    else:
        outro(ctx, t, 21.0, "Windows: F4 while editing", "Mac: Cmd + T")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[9.05, 9.1],
                   whooshes=[0.0, 3.0, 8.0, 15.0, 21.0],
                   pops=[3.8 + 0.18 * i for i in range(len(ITEMS) - 1)] + [5.6, 21.2],
                   dings=[(9.6, 1319)] + [(11.0 + 0.18 * i, 1047 * 2 ** (i * 2 / 12)) for i in range(len(ITEMS) - 1)]
                   + [(15.6, 1047), (17.0, 1319), (18.4, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
