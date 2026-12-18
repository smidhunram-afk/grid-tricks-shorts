import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 70, 650, 72
COLW = [60, 210, 230, 40, 210, 190]  # row#, A Item, B Price, C (gap), D Item, E Price
PRICES = [("Chair", 120), ("Desk", 250), ("Lamp", 45), ("Mouse", 30), ("Screen", 300)]   # D2:E6
ORDER = ["Desk", "Lamp", "Stool", "Mouse", "Shelf", "Chair"]                             # A2:A7
LOOK = dict(PRICES)
VALS = [LOOK.get(n) for n in ORDER]          # exact-match VLOOKUP; None = #N/A
MISS = [i for i, v in enumerate(VALS) if v is None]
TOTAL = sum(v for v in VALS if v is not None)  # SUM skips the text "Not found"
TOT = 2 + len(ORDER)                           # total row 8
NROWS = TOT
INNER = f"VLOOKUP(A2,$D$2:$E${1 + len(PRICES)},2,FALSE)"
NEWTXT = "Not found"
DRED = (0.80, 0.10, 0.12)
GOOD = (0.05, 0.45, 0.25)
SELB = (0.10, 0.55, 0.30)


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
    text(ctx, "fx", X0 + 20, fy + 47, 28, MUTED, align="left")
    x = X0 + 66
    for s, col in segs:
        x += text(ctx, s, x, fy + 46, 25, col, align="left", mono=True)


def sheet(ctx, t, fix=None, active=None, flash=False, alpha=1.0):
    """fix: time the IFERROR version is copied down (None = errors showing)."""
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
    ctx.set_source_rgb(0.94, 0.95, 0.97)
    ctx.rectangle(cx(1), rowy(TOT), COLW[1] + COLW[2], RH)
    ctx.fill()

    def prog(i):
        return 0.0 if fix is None else clamp((t - fix - 0.16 * i) / 0.3)

    bad_cells = [(i, rowy(2 + i)) for i in MISS] + [(len(ORDER), rowy(TOT))]
    for i, y in bad_cells:
        k = prog(i)
        pulse = 1.0 if not flash else 0.65 + 0.35 * math.sin(t * 9)
        ctx.set_source_rgba(1.0, 0.82, 0.84, (1 - k) * pulse)
        ctx.rectangle(cx(2), y, COLW[2], RH)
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
    for c, s in ((1, "Order"), (4, "Item")):
        text(ctx, s, cx(c) + 20, rowy(1) + 47, 28, INK, align="left")
    for c in (3, 6):
        text(ctx, "Price", cx(c) - 20, rowy(1) + 47, 28, INK, align="right")
    for i, (n, p) in enumerate(PRICES):
        text(ctx, n, cx(4) + 20, rowy(2 + i) + 47, 28, INK, bold=False, align="left")
        text(ctx, str(p), cx(6) - 20, rowy(2 + i) + 47, 28, INK, bold=False, align="right")
    for i, n in enumerate(ORDER):
        y = rowy(2 + i) + 47
        text(ctx, n, cx(1) + 20, y, 28, INK, bold=False, align="left")
        if VALS[i] is not None:
            text(ctx, str(VALS[i]), cx(3) - 20, y, 28, INK, bold=False, align="right")
    text(ctx, "Total", cx(1) + 20, rowy(TOT) + 47, 28, INK, align="left")
    for i, y in bad_cells:
        k = prog(i)
        last = i == len(ORDER)
        if k <= 0:
            text(ctx, "#N/A", cx(2) + COLW[2] / 2, y + 47, 28, DRED)
        elif last:
            text(ctx, str(TOTAL), cx(3) - 20, y + 47, 32, GOOD, align="right", scale=pop(k) if k < 1 else 1)
        else:
            text(ctx, NEWTXT, cx(2) + 20, y + 47, 28, GOOD, align="left", scale=pop(k) if k < 1 else 1)
    if active is not None:
        ctx.set_source_rgb(*SELB)
        ctx.set_line_width(5)
        ctx.rectangle(cx(2), rowy(active), COLW[2], RH)
        ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def typed(word, t, start, dur):
    return word[:int(clamp((t - start) / dur) * len(word))]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Ugly errors?", "HIDE #N/A", YELLOW, 0.0)
        sheet(ctx, t, fix=1.5, alpha=0.45 + 0.55 * ease(t / 0.5))
        caption(ctx, t, "One word fixes it", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "One missing item", "BREAKS IT ALL", RED, 3.0)
        if t < 5.6:
            fx_bar(ctx, [("=" + INNER, INK)])
            sheet(ctx, t, flash=True, active=2)
        else:
            fx_bar(ctx, [(f"=SUM(B2:B{TOT - 1})", INK)])
            sheet(ctx, t, flash=True, active=TOT)
        caption(ctx, t, "Not in the price list = #N/A", 3.4, 5.6, WHITE)
        caption(ctx, t, "Now the total is broken too", 5.6, 8.0, RED)
    elif t < 15.5:
        title(ctx, t, "Wrap it in", "IFERROR", TEAL, 8.0)
        a = typed("IFERROR(", t, 8.8, 0.8)
        b = typed(f',"{NEWTXT}")', t, 10.2, 1.2)
        fx_bar(ctx, [("=", INK), (a, BLUE), (INNER, INK), (b, GOOD)])
        sheet(ctx, t, fix=12.2, active=2)
        caption(ctx, t, "Type IFERROR( in front", 8.4, 10.1, WHITE)
        caption(ctx, t, "Then what to show instead", 10.1, 12.1, WHITE)
        caption(ctx, t, "Copy it down", 12.1, 13.5, WHITE)
        caption(ctx, t, "The total works again", 13.5, 15.5, TEAL)
    elif t < 21.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.5)
        sheet(ctx, t, fix=0.0)
        benefits(ctx, t, [(16.1, "Clean, readable sheets"), (17.5, "Totals keep working"),
                          (18.9, "Show any text you like")], 15.5)
    else:
        outro(ctx, t, 21.0, "Works in Excel 2007 and later", "Only want #N/A? Use IFNA (2013+)")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.8 + 0.1 * i for i in range(8)] + [10.2 + 0.1 * i for i in range(12)],
                   whooshes=[0.0, 3.0, 8.0, 15.5, 21.0],
                   pops=[1.8, 3.4, 5.6, 12.1, 21.2],
                   dings=[(12.2 + 0.16 * i, 1047 * 2 ** (j * 4 / 12)) for j, i in enumerate(MISS + [len(ORDER)])]
                   + [(16.1, 1047), (17.5, 1319), (18.9, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
