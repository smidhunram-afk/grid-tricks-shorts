"""Small reusable sheet drawing helpers for Grid Tricks Shorts (used from short20 on)."""
from gt_engine import *

GOOD = (0.05, 0.45, 0.25)
DRED = (0.80, 0.10, 0.12)
SELB = (0.10, 0.55, 0.30)
RH = 92
RN = 60          # width of the row-number column


def sheet(ctx, x0, y0, colw, rows, active=None, ants=None, t=0.0, alpha=1.0, letters="ABCDEFG", pick=(), rownums=None):
    """rownums: optional list of row numbers to show instead of 1, 2, 3..."""
    """rows[r][c] = None, or (text, colour, align, bold). Row 1 is rows[0].
    active = (c0, r0, c1, r1) green box; ants = same, dashed copy border. r is the sheet row number, c from 0."""
    ctx.push_group()
    xs = [x0 + RN]
    for w in colw:
        xs.append(xs[-1] + w)
    tw, h = xs[-1] - x0, RH * (len(rows) + 1)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, x0, y0, tw, h, 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(x0, y0, tw, RH)
    ctx.fill()
    ctx.rectangle(x0, y0, RN, h)
    ctx.fill()
    for c in pick:
        ctx.set_source_rgb(0.75, 0.90, 0.82)
        ctx.rectangle(xs[c], y0, colw[c], RH)
        ctx.fill()
    for c in range(len(colw)):
        text(ctx, letters[c], (xs[c] + xs[c + 1]) / 2, y0 + 57, 30, MUTED)
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, len(rows) + 1):
        ctx.move_to(x0, y0 + RH * r)
        ctx.line_to(x0 + tw, y0 + RH * r)
    for x in xs[:-1]:
        ctx.move_to(x, y0)
        ctx.line_to(x, y0 + h)
    ctx.stroke()
    for r, row in enumerate(rows, 1):
        y = y0 + RH * r
        text(ctx, str(rownums[r - 1] if rownums else r), x0 + RN / 2, y + 57, 21 if rownums and rownums[r - 1] > 999 else 28, MUTED)
        for c, v in enumerate(row):
            if not v or not v[0]:
                continue
            s, col, al, bold = v
            ctx.save()
            ctx.rectangle(xs[c] + 2, y, colw[c] - 4, RH)
            ctx.clip()
            text(ctx, s, xs[c] + 18 if al == "left" else xs[c + 1] - 18, y + 58, 36, col, bold=bold, align=al)
            ctx.restore()
    for box, dash in ((active, False), (ants, True)):
        if box:
            c0, r0, c1, r1 = box
            ctx.set_source_rgb(*SELB)
            ctx.set_line_width(6)
            if dash:
                ctx.set_dash([18, 12], -t * 40)
            ctx.rectangle(xs[c0], y0 + RH * r0, xs[c1 + 1] - xs[c0], RH * (r1 - r0 + 1))
            ctx.stroke()
            ctx.set_dash([])
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    return xs


def fx_bar(ctx, x0, y0, w, segs):
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, x0, y0 - 110, w, 74, 12)
    ctx.fill()
    text(ctx, "fx", x0 + 20, y0 - 63, 28, MUTED, align="left")
    x = x0 + 76
    for s, col in segs:
        x += text(ctx, s, x, y0 - 60, 40, col, align="left", mono=True)


def typed(word, t, start, dur):
    return word[:int(clamp((t - start) / dur) * len(word))]
