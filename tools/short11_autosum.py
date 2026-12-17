import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 70, 640, 72
COLW = [60, 230, 160, 160, 160, 170]  # row#, Name (A), Jan (B), Feb (C), Mar (D), Total (E)
MONTHS = ["Jan", "Feb", "Mar"]
DATA = [("Ava", [42, 38, 51]), ("Ben", [35, 40, 37]), ("Chloe", [28, 33, 45]),
        ("Dev", [50, 47, 52]), ("Emma", [31, 36, 29])]
FIRST, LAST = 2, 1 + len(DATA)   # data rows 2-6
TOT = LAST + 1                    # total row 7
NROWS = TOT
COL_TOT = [sum(v[j] for _, v in DATA) for j in range(3)]       # =SUM(B2:B6) etc.
ROW_TOT = [sum(v) for _, v in DATA]                             # =SUM(B2:D2) etc.
GRAND = sum(COL_TOT)
assert GRAND == sum(ROW_TOT)
SELB = (0.30, 0.55, 0.98)
GOOD = (0.05, 0.45, 0.25)
OLD_FX = "=SUM(B2:B6)"


def cx(i):
    return X0 + sum(COLW[:i])


def rowy(r):
    return Y0 + RH * r


def fx_bar(ctx, s):
    tw = sum(COLW)
    fy = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, tw, 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 24, fy + 48, 30, MUTED, align="left")
    text(ctx, s, X0 + 80, fy + 48, 30, INK, align="left", mono=True)


def sheet(ctx, t, sel=0.0, sums=None, typing="", active=None, alpha=1.0):
    """sums: time the totals appear (None = never). typing: text being typed in B7."""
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
    for i, L in enumerate("ABCDE"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 47, 28, MUTED)
    ctx.set_source_rgba(0.94, 0.95, 0.97, 1)
    ctx.rectangle(cx(1), rowy(TOT), tw - COLW[0], RH)
    ctx.fill()
    if sel > 0:
        ctx.set_source_rgba(*SELB, 0.14 * sel)
        ctx.rectangle(cx(2), rowy(FIRST), cx(6) - cx(2), RH * (TOT - FIRST + 1))
        ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, NROWS + 1):
        ctx.move_to(X0, rowy(r))
        ctx.line_to(X0 + tw, rowy(r))
    for c in range(1, 6):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + RH * (NROWS + 1))
    ctx.stroke()
    for r in range(1, NROWS + 1):
        text(ctx, str(r), X0 + COLW[0] / 2, rowy(r) + 47, 26, MUTED)
    text(ctx, "Name", cx(1) + 20, rowy(1) + 47, 28, INK, align="left")
    for j, m in enumerate(MONTHS):
        text(ctx, m, cx(j + 3) - 20, rowy(1) + 47, 28, INK, align="right")
    text(ctx, "Total", cx(6) - 20, rowy(1) + 47, 28, INK, align="right")
    text(ctx, "Total", cx(1) + 20, rowy(TOT) + 47, 28, INK, align="left")
    for i, (name, vals) in enumerate(DATA):
        y = rowy(FIRST + i) + 47
        text(ctx, name, cx(1) + 20, y, 28, INK, bold=False, align="left")
        for j, v in enumerate(vals):
            text(ctx, str(v), cx(j + 3) - 20, y, 28, INK, bold=False, align="right")
    if typing:
        text(ctx, typing, cx(2) + 8, rowy(TOT) + 47, 20, INK, bold=False, align="left", mono=True)
    if sums is not None and t >= sums:
        cells = [(cx(j + 3), rowy(TOT), COL_TOT[j]) for j in range(3)]
        cells += [(cx(6), rowy(FIRST + i), ROW_TOT[i]) for i in range(len(DATA))]
        cells += [(cx(6), rowy(TOT), GRAND)]
        for n, (x, y, v) in enumerate(cells):
            k = clamp((t - sums - 0.09 * n) / 0.3)
            if k > 0:
                text(ctx, str(v), x - 20, y + 47, 30, GOOD, align="right", alpha=ease(k),
                     scale=pop(k) if k < 1 else 1.0)
    if sel > 0:
        ctx.set_source_rgba(*SELB, sel)
        ctx.set_line_width(4)
        ctx.rectangle(cx(2), rowy(FIRST), cx(6) - cx(2), RH * (TOT - FIRST + 1))
        ctx.stroke()
    if active is not None:
        c, r = active
        ctx.set_source_rgb(0.10, 0.55, 0.30)
        ctx.set_line_width(5)
        ctx.rectangle(cx(c), rowy(r), COLW[c], RH)
        ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def typed(word, t, start, dur):
    n = int(clamp((t - start) / dur) * len(word))
    return word[:n]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Every total", "IN 1 SECOND", YELLOW, 0.0)
        sheet(ctx, t, sums=0.0, alpha=ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "Rows and columns at once", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still typing", "=SUM( ?", RED, 3.0)
        s = typed(OLD_FX, t, 3.5, 2.6)
        fx_bar(ctx, s)
        sheet(ctx, t, typing=s, active=(2, TOT))
        caption(ctx, t, "One total at a time...", 3.6, 5.8, WHITE)
        caption(ctx, t, "...8 totals to go", 5.8, 8.0, RED)
    elif t < 15.0:
        title(ctx, t, "The fast way", "ALT + =", TEAL, 8.0)
        sel = ease((t - 8.3) / 0.4)
        if t < 12.6:
            fx_bar(ctx, "")
            sheet(ctx, t, sel=sel, sums=9.7)
        else:
            fx_bar(ctx, OLD_FX)
            sheet(ctx, t, sums=0.0, active=(2, TOT))
        if t < 11.0:
            keycaps(ctx, t, ["Alt", "="], 9.0, y=1340)
        caption(ctx, t, "Select data + empty totals", 8.3, 9.7, WHITE)
        caption(ctx, t, "Every total, done", 9.7, 12.6, TEAL)
        caption(ctx, t, "Real SUM formulas", 12.6, 15.0, YELLOW)
    elif t < 21.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.0)
        sheet(ctx, t, sums=0.0)
        benefits(ctx, t, [(15.6, "Picks the range for you"), (17.0, "Rows + columns at once"),
                          (18.4, "No typos in ranges")], 15.0)
    else:
        outro(ctx, t, 21.0, "Windows: Alt + =", "Mac: Cmd + Shift + T")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        n_cells = 3 + len(DATA) + 1
        make_audio(out + ".wav", DUR,
                   clicks=[3.5 + 2.6 * i / len(OLD_FX) for i in range(len(OLD_FX))] + [9.35, 9.4],
                   whooshes=[0.0, 3.0, 8.0, 15.0, 21.0],
                   pops=[3.6, 5.8, 8.3, 12.6, 21.2],
                   dings=[(9.7 + 0.09 * n, 1047 * 2 ** ((n % 8) / 12)) for n in range(0, n_cells, 3)]
                   + [(15.6, 1047), (17.0, 1319), (18.4, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
