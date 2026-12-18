import sys
from gt_engine import *

DUR = 26.0
X0, Y0, RH = 110, 530, 70
COLW = [70, 330, 250, 210]  # row#, Name (A), Team (B), Score (C)
# None = empty row. Chloe has a missing score on purpose: her row must NOT be deleted.
ROWS = [("Ava", "Sales", "42"), None, ("Ben", "Admin", "35"), None, ("Chloe", "Sales", ""),
        ("Dev", "Stock", "50"), None, None, ("Emma", "Admin", "31")]
FIRST, LAST = 2, 1 + len(ROWS)
BLANKS = [i for i, r in enumerate(ROWS) if r is None]
KEPT = [i for i, r in enumerate(ROWS) if r is not None]
SELB = (0.30, 0.55, 0.98)
LRED = (1.0, 0.80, 0.82)
SCAN = [3.5 + 0.95 * i for i in range(len(BLANKS))]   # old way: one blank row at a time


def cx(i):
    return X0 + sum(COLW[:i])


def sheet(ctx, t, sel=0.0, blanks=0.0, whole=0.0, gone=0.0, old=None, flag=0.0, alpha=1.0):
    """gone 0-1 collapses the empty rows. old = index into BLANKS being right-clicked."""
    ctx.push_group()
    tw = sum(COLW)
    hs = [RH] + [RH * (1 - ease(gone)) if r is None else RH for r in ROWS]
    ys = [Y0 + RH]
    for h in hs:
        ys.append(ys[-1] + h)
    bottom = Y0 + RH * (2 + len(ROWS))           # sheet keeps its size, empty rows below
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, bottom - Y0, 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], bottom - Y0)
    ctx.fill()
    for i, L in enumerate("ABC"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 46, 28, MUTED)
    if sel > 0:
        ctx.set_source_rgba(*SELB, 0.16 * sel)
        ctx.rectangle(cx(1), ys[1], COLW[1], ys[-1] - ys[1])
        ctx.fill()
    for n, i in enumerate(BLANKS):
        y, h = ys[i + 1], hs[i + 1]
        if h < 1:
            continue
        if blanks > 0:
            ctx.set_source_rgba(*SELB, 0.55 * blanks)
            ctx.rectangle(cx(1), y, COLW[1], h)
            ctx.fill()
        if whole > 0:
            ctx.set_source_rgba(*LRED, whole)
            ctx.rectangle(cx(1), y, tw - COLW[0], h)
            ctx.fill()
        if old == n:
            ctx.set_source_rgb(*LRED)
            ctx.rectangle(cx(1), y, tw - COLW[0], h)
            ctx.fill()
    if flag > 0:
        i = [k for k in KEPT if ROWS[k][2] == ""][0]
        ctx.set_source_rgba(*YELLOW, 0.35 * flag)
        ctx.rectangle(cx(1), ys[i + 1], tw - COLW[0], RH)
        ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    lines = ys[:]
    while lines[-1] + RH < bottom - 2:
        lines.append(lines[-1] + RH)
    for y in lines:
        if y < bottom - 2:
            ctx.move_to(X0, y)
            ctx.line_to(X0 + tw, y)
    for c in range(1, 4):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), bottom)
    ctx.stroke()
    if 0 < gone < 1:                              # numbers only when rows are still
        pass
    else:
        for r in range(1, LAST + 1):
            text(ctx, str(r), X0 + COLW[0] / 2, Y0 + RH * r + 46, 26, MUTED)
    for s, c, al in (("Name", 1, "left"), ("Team", 2, "left"), ("Score", 4, "right")):
        text(ctx, s, cx(c) + (20 if al == "left" else -20), ys[0] + 46, 30, INK, align=al)
    for i in KEPT:
        n, tm, sc = ROWS[i]
        y = ys[i + 1] + 46
        text(ctx, n, cx(1) + 20, y, 30, INK, bold=False, align="left")
        text(ctx, tm, cx(2) + 20, y, 30, INK, bold=False, align="left")
        if sc:
            text(ctx, sc, cx(4) - 20, y, 30, INK, bold=False, align="right")
    if sel > 0:
        ctx.set_source_rgba(*SELB, sel)
        ctx.set_line_width(5)
        ctx.rectangle(cx(1), ys[1], COLW[1], ys[-1] - ys[1])
        ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def dialog(ctx, t, start, end, name, option):
    """Small Excel-style dialog with one option picked."""
    if not (start <= t < end):
        return
    a = ease((t - start) / 0.3)
    x, y, w, h = 190, 1345, 700, 190
    ctx.set_source_rgba(0.97, 0.98, 0.99, a)
    rrect(ctx, x, y, w, h, 18)
    ctx.fill()
    text(ctx, name, x + 34, y + 58, 34, INK, alpha=a, align="left")
    k = clamp((t - start - 0.35) / 0.25)
    ctx.set_source_rgba(*BLUE, a)
    ctx.set_line_width(5)
    ctx.new_path()
    ctx.arc(x + 56, y + 125, 19, 0, 2 * math.pi)
    ctx.stroke()
    if k > 0:
        ctx.set_source_rgba(*BLUE, k)
        ctx.arc(x + 56, y + 125, 10 * pop(k), 0, 2 * math.pi)
        ctx.fill()
    text(ctx, option, x + 96, y + 138, 38, INK, alpha=a, align="left", bold=False)
    ctx.set_source_rgba(*BLUE, a)
    rrect(ctx, x + w - 190, y + 92, 150, 66, 12)
    ctx.fill()
    text(ctx, "OK", x + w - 115, y + 137, 34, WHITE, alpha=a)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Blank rows?", "GONE AT ONCE", YELLOW, 0.0)
        sheet(ctx, t, whole=0.9, gone=clamp((t - 1.5) / 0.7), alpha=0.45 + 0.55 * ease(t / 0.5))
        caption(ctx, t, "No deleting one by one", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still deleting", "ONE BY ONE?", RED, 3.0)
        n = int(clamp((t - SCAN[0]) / (0.95 * len(BLANKS)), 0, 0.999) * len(BLANKS))
        sheet(ctx, t, old=n)
        caption(ctx, t, "Right-click, Delete...", 3.4, 5.6, WHITE)
        caption(ctx, t, "...again and again", 5.6, 8.0, RED)
    elif t < 16.5:
        title(ctx, t, "Select them all", "GO TO SPECIAL", TEAL, 8.0)
        sheet(ctx, t, sel=ease((t - 8.3) / 0.4) * (1 - clamp((t - 11.3) / 0.2)),
              blanks=clamp((t - 11.3) / 0.25), whole=clamp((t - 14.0) / 0.2),
              gone=clamp((t - 14.4) / 0.7), flag=clamp((t - 15.2) / 0.3))
        if 9.2 <= t < 10.4:
            keycaps(ctx, t, ["Ctrl", "G"], 9.2)
        dialog(ctx, t, 10.4, 11.9, "Special...", "Blanks")
        if 11.9 <= t < 13.1:
            keycaps(ctx, t, ["Ctrl", "\u2212"], 11.9)
        dialog(ctx, t, 13.1, 14.4, "Delete", "Entire row")
        caption(ctx, t, "Select the Name column", 8.3, 10.4, WHITE)
        caption(ctx, t, "Click Special, then Blanks", 10.4, 11.9, WHITE)
        caption(ctx, t, "Ctrl and minus to delete", 11.9, 14.4, WHITE)
        caption(ctx, t, "Missing score? Row stays", 15.0, 16.5, YELLOW)
    elif t < 22.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.5)
        sheet(ctx, t, gone=1.0)
        benefits(ctx, t, [(17.1, "Every blank row at once"), (18.5, "Keeps your row order"),
                          (19.9, "No formulas needed")], 16.5)
    else:
        outro(ctx, t, 22.0, "Works in Excel on Windows", "and Mac (Ctrl + G on both)")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=SCAN + [9.55, 9.6, 10.75, 12.25, 12.3, 13.45],
                   whooshes=[0.0, 1.5, 3.0, 8.0, 14.4, 16.5, 22.0],
                   pops=[8.3, 10.4, 11.3, 13.1, 22.2],
                   dings=[(14.9, 1319), (17.1, 1047), (18.5, 1319), (19.9, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
