import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 80, 600, 72
COLW = [70, 425, 425]  # row#, Customer (A), Unique (B)
NAMES = ["Sarah", "James", "Sarah", "Priya", "Tom", "James", "Aisha", "Sarah", "Tom"]
UNIQ = list(dict.fromkeys(NAMES))  # same order as Excel UNIQUE: first appearance
LAST = 1 + len(NAMES)  # last data row number
FORMULA = f"=UNIQUE(A2:A{LAST})"
DUPES = [i for i, n in enumerate(NAMES) if n in NAMES[:i]]


def cx(i):
    return X0 + sum(COLW[:i])


def sheet(ctx, t, fx_text="", typed_b2="", dupes=0.0, spill_start=None, alpha=1.0):
    ctx.push_group()
    tw = sum(COLW)
    fy = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, tw, 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 24, fy + 48, 30, MUTED, align="left")
    text(ctx, fx_text, X0 + 80, fy + 48, 30, INK, align="left", mono=True)
    nrows = 1 + len(NAMES)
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
    # duplicate highlight
    if dupes > 0:
        for i in DUPES:
            ctx.set_source_rgba(*RED, 0.28 * dupes)
            ctx.rectangle(cx(1), hy + RH * (i + 1), COLW[1], RH)
            ctx.fill()
    # spill range highlight
    if spill_start is not None and t >= spill_start:
        k = ease((t - spill_start) / 0.3)
        ctx.set_source_rgba(0.30, 0.55, 0.98, 0.10 * k)
        ctx.rectangle(cx(2), hy + RH, COLW[2], RH * len(UNIQ))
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
    text(ctx, "Customer", cx(1) + 20, hy + 47, 28, INK, align="left")
    text(ctx, "Unique list", cx(2) + 20, hy + 47, 28, INK, align="left")
    for r, n in enumerate(NAMES):
        y = hy + RH * (r + 1) + 47
        text(ctx, n, cx(1) + 20, y, 28, INK, bold=False, align="left")
    if typed_b2:
        text(ctx, typed_b2, cx(2) + 20, hy + RH + 47, 26, INK, bold=False, align="left", mono=True)
    elif spill_start is not None:
        for r, n in enumerate(UNIQ):
            st = spill_start + r * 0.18
            if t < st:
                continue
            k = clamp((t - st) / 0.25)
            ctx.set_source_rgba(*GREEN, 0.25 * (1 - k))
            ctx.rectangle(cx(2), hy + RH * (r + 1), COLW[2], RH)
            ctx.fill()
            text(ctx, n, cx(2) + 20, hy + RH * (r + 1) + 47, 28, INK, bold=False, align="left", scale=pop(k))
        # blue spill border
        k = ease((t - spill_start) / 0.3)
        if k > 0:
            ctx.set_source_rgba(0.30, 0.55, 0.98, k)
            ctx.set_line_width(3)
            ctx.rectangle(cx(2), hy + RH, COLW[2], RH * len(UNIQ))
            ctx.stroke()
    # active cell B2
    ctx.set_source_rgb(0.10, 0.55, 0.30)
    ctx.set_line_width(5)
    ctx.rectangle(cx(2), hy + RH, COLW[2], RH)
    ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def typed(word, t, start, dur):
    n = int(clamp((t - start) / dur) * len(word))
    return word[:n]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Remove duplicates", "WITH 1 FORMULA", YELLOW, 0.0)
        sheet(ctx, t, alpha=ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "And keep your original list", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Same names", "OVER AND OVER", RED, 3.0)
        sheet(ctx, t, dupes=ease((t - 3.6) / 0.5))
        caption(ctx, t, "Remove Duplicates deletes rows", 3.8, 6.0, WHITE)
        caption(ctx, t, "...and never updates", 6.0, 8.0, RED)
    elif t < 15.0:
        title(ctx, t, "Meet", "UNIQUE", TEAL, 8.0)
        w = typed(FORMULA, t, 8.4, 1.6)
        if t < 10.6:
            sheet(ctx, t, fx_text=w, typed_b2=w)
            if t >= 10.0:
                keycaps(ctx, t, ["Enter"], 10.0, y=1400)
        else:
            sheet(ctx, t, fx_text=FORMULA, spill_start=10.6)
        caption(ctx, t, "Type it in one cell", 8.6, 10.6, WHITE)
        caption(ctx, t, "Each name once", 10.6, 12.8, TEAL)
        caption(ctx, t, "Spills down by itself", 12.8, 15.0, YELLOW)
    elif t < 20.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.0)
        sheet(ctx, t, fx_text=FORMULA, spill_start=0.0)
        benefits(ctx, t, [(15.6, "Original list stays safe"), (16.9, "Updates when data changes"),
                          (18.2, "Add SORT( ) for A to Z")], 15.0)
    else:
        outro(ctx, t, 20.0, "Works in Excel 365 and Excel 2021+", None)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.4 + 0.1 * i for i in range(16)] + [10.35, 10.4],
                   whooshes=[0.0, 3.0, 8.0, 15.0, 20.0],
                   pops=[3.6, 6.0, 20.2],
                   dings=[(10.6 + 0.18 * i, 1047 * 2 ** (i * 2 / 12)) for i in range(len(UNIQ))]
                   + [(15.6, 1047), (16.9, 1319), (18.2, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
