import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 80, 600, 72
COLW = [70, 330, 140, 180, 200]  # row#, Supplier, Qty, Price, Total
ROWS = [("Alpha Supplies", 4, 12.50), ("Bright Office Co", 10, 3.20), ("Coast Freight", 2, 85.00),
        ("Delta Electrical", 6, 18.75), ("Echo Print", 3, 41.00), ("Fern Fuel", 8, 9.90)]
NEW = ("Grove Catering", 5, 22.40)
HEADERS = ["Supplier", "Qty", "Price", "Total"]


def cx(i):
    return X0 + sum(COLW[:i])


def money(v):
    return f"{v:,.2f}"


def table(ctx, t, styled, new_row, new_total, alpha=1.0):
    ctx.push_group()
    tw = sum(COLW)
    nrows = 1 + len(ROWS) + (1 if new_row > 0 else 0)
    hdr_bg = HEAD
    # sheet background
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, RH * (nrows + 1), 12)
    ctx.fill()
    # column letter strip
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], RH * (nrows + 1))
    ctx.fill()
    for i, L in enumerate("ABCD"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 47, 28, MUTED)
    # header row (row 1)
    hy = Y0 + RH
    if styled > 0:
        ctx.set_source_rgba(0.13, 0.45, 0.85, styled)
        ctx.rectangle(cx(1), hy, tw - COLW[0], RH)
        ctx.fill()
    # banding
    for r in range(len(ROWS) + (1 if new_row > 0 else 0)):
        y = hy + RH * (r + 1)
        if styled > 0 and r % 2 == 0:
            ctx.set_source_rgba(0.86, 0.92, 1.0, styled)
            ctx.rectangle(cx(1), y, tw - COLW[0], RH)
            ctx.fill()
    if new_row > 0:
        y = hy + RH * (len(ROWS) + 1)
        ctx.set_source_rgba(*YELLOW, 0.35 * (1 - clamp((t - 13.8) / 1.0)) * new_row)
        ctx.rectangle(cx(1), y, tw - COLW[0], RH)
        ctx.fill()
    # grid lines
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, nrows + 1):
        ctx.move_to(X0, Y0 + RH * r)
        ctx.line_to(X0 + tw, Y0 + RH * r)
    for c in range(1, 5):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + RH * (nrows + 1))
    ctx.stroke()
    # row numbers
    for r in range(nrows):
        text(ctx, str(r + 1), X0 + COLW[0] / 2, hy + RH * r + 47, 26, MUTED)
    # header text
    hc = tuple(a * (1 - styled) + b * styled for a, b in zip(INK, WHITE))
    for i, h in enumerate(HEADERS):
        if i == 0:
            text(ctx, h, cx(1) + 20, hy + 47, 28, hc, align="left")
        else:
            text(ctx, h, cx(i + 2) - 20 - 34 * styled, hy + 47, 28, hc, align="right")
        if styled > 0:
            # filter arrow button
            bx = cx(i + 2) - 44
            ctx.set_source_rgba(1, 1, 1, 0.9 * styled)
            rrect(ctx, bx, hy + 18, 32, 36, 6)
            ctx.fill()
            ctx.set_source_rgba(0.13, 0.45, 0.85, styled)
            ctx.move_to(bx + 8, hy + 31)
            ctx.line_to(bx + 24, hy + 31)
            ctx.line_to(bx + 16, hy + 43)
            ctx.close_path()
            ctx.fill()
    # body
    data = list(ROWS) + ([NEW] if new_row > 0 else [])
    for r, (name, q, p) in enumerate(data):
        y = hy + RH * (r + 1) + 47
        a = new_row if r == len(ROWS) else 1.0
        text(ctx, name, cx(1) + 20, y, 28, INK, bold=False, align="left", alpha=a)
        text(ctx, str(q), cx(3) - 20, y, 28, INK, bold=False, align="right", alpha=a)
        text(ctx, money(p), cx(4) - 20, y, 28, INK, bold=False, align="right", alpha=a)
        if r < len(ROWS):
            text(ctx, money(q * p), cx(5) - 20, y, 28, INK, bold=False, align="right")
        elif new_total > 0:
            text(ctx, money(q * p), cx(5) - 20, y, 30, (0.05, 0.55, 0.45), align="right",
                 alpha=ease(new_total), scale=pop(new_total))
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Your data isn't", "a TABLE yet", YELLOW, 0.0)
        table(ctx, t, 0, 0, 0, ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "One shortcut fixes that", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "The slow way", "PLAIN RANGE", RED, 3.0)
        table(ctx, t, 0, 0, 0)
        caption(ctx, t, "New row? Fix every formula", 3.5, 5.8, WHITE)
        caption(ctx, t, "Filters? Set them up by hand", 5.8, 8.0, RED)
    elif t < 15.0:
        title(ctx, t, "The fast way", "CTRL + T", TEAL, 8.0)
        styled = ease((t - 9.5) / 0.8)
        new_row = ease((t - 11.5) / 0.4)
        new_total = clamp((t - 12.2) / 0.5)
        table(ctx, t, styled, new_row, new_total)
        if t < 11.3:
            keycaps(ctx, t, ["Ctrl", "T"], 8.6, y=1290)
        caption(ctx, t, "Instant table", 9.8, 11.5, TEAL)
        caption(ctx, t, "Add a row... it joins in", 11.5, 13.2, YELLOW)
        caption(ctx, t, "Total fills itself", 13.2, 15.0, TEAL)
    elif t < 21.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.0)
        table(ctx, t, 1, 1, 1)
        benefits(ctx, t, [(15.6, "Grows with new rows"), (17.0, "Formulas fill down"),
                          (18.4, "Filters + stripes built in")], 15.0)
    else:
        outro(ctx, t, 21.0, "Works in Excel 2007 and later", None)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.95, 9.0],
                   whooshes=[0.0, 3.0, 8.0, 15.0, 21.0],
                   pops=[3.5, 5.8, 9.5, 11.5, 21.2],
                   dings=[(12.2, 1568), (15.6, 1047), (17.0, 1319), (18.4, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
