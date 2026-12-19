import sys
from gt_engine import *

DUR = 26.0
X0, Y0, RH = 80, 520, 70
COLW = [70, 230, 320, 300]              # row#, Order (A), City (B), Amount (C)
TW = sum(COLW)
ROWS = [("1001", "Darwin", 240), ("1002", "Perth", 85), ("1003", "Cairns", 410), ("1004", "Darwin", 132),
        ("1005", "Hobart", 60), ("1006", "Perth", 275), ("1007", "Darwin", 98), ("1008", "Cairns", 150),
        ("1009", "Hobart", 320), ("1010", "Darwin", 505)]
PICK = "Darwin"
HIT = [i for i, r in enumerate(ROWS) if r[1] == PICK]
CITIES = sorted({r[1] for r in ROWS})
BOTTOM = Y0 + RH * (2 + len(ROWS))
XLG = (0.10, 0.50, 0.28)


def cx(i):
    return X0 + sum(COLW[:i])


def arrow(ctx, x, y, a, on):
    """Filter button; on = this column is filtered (funnel icon)."""
    if a <= 0:
        return
    ctx.set_source_rgba(1, 1, 1, a)
    rrect(ctx, x, y, 44, 44, 6)
    ctx.fill()
    ctx.set_source_rgba(0.55, 0.58, 0.64, a)
    ctx.set_line_width(2.5)
    rrect(ctx, x, y, 44, 44, 6)
    ctx.stroke()
    ctx.set_source_rgba(*(XLG if on else INK), a)
    if on:
        pts = [(9, 11), (35, 11), (25, 24), (25, 36), (19, 32), (19, 24)]
    else:
        pts = [(12, 17), (32, 17), (22, 29)]
    ctx.move_to(x + pts[0][0], y + pts[0][1])
    for px, py in pts[1:]:
        ctx.line_to(x + px, y + py)
    ctx.close_path()
    ctx.fill()


def sheet(ctx, arrows=0.0, filt=0.0, scan=None, cell=0.0, hits=0.0, alpha=1.0):
    ctx.push_group()
    hid = ease(filt)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, TW, BOTTOM - Y0, 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, TW, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], BOTTOM - Y0)
    ctx.fill()
    for i, L in enumerate("ABC"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 46, 28, MUTED)
    hy = Y0 + RH
    ctx.set_source_rgb(0.88, 0.93, 1.0)
    ctx.rectangle(cx(1), hy, TW - COLW[0], RH)
    ctx.fill()
    text(ctx, "1", X0 + COLW[0] / 2, hy + 46, 26, MUTED)
    for i, h in enumerate(["Order", "City", "Amount"]):
        text(ctx, h, cx(i + 1) + 20, hy + 46, 30, INK, align="left")
        arrow(ctx, cx(i + 2) - 56, hy + 13, arrows, i == 1 and filt > 0.5)
    y = hy + RH
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for yy in (hy, y):
        ctx.move_to(X0, yy)
        ctx.line_to(X0 + TW, yy)
    ctx.stroke()
    for i, (o, c, amt) in enumerate(ROWS):
        h = RH if i in HIT else RH * (1 - hid)
        if h < 1:
            continue
        a = 1.0 if i in HIT else clamp(1 - hid * 1.6)
        if hits > 0 and i in HIT:
            ctx.set_source_rgba(*TEAL, 0.22 * hits)
            ctx.rectangle(cx(1), y, TW - COLW[0], h)
            ctx.fill()
        if scan == i:
            ctx.set_source_rgb(1.0, 0.86, 0.87)
            ctx.rectangle(cx(1), y, TW - COLW[0], h)
            ctx.fill()
        if a > 0:
            b = y + h - RH + 46
            numc = tuple(MUTED[k] + (BLUE[k] - MUTED[k]) * hid for k in range(3))
            text(ctx, str(i + 2), X0 + COLW[0] / 2, b, 26, numc, alpha=a)
            text(ctx, o, cx(1) + 20, b, 30, INK, bold=False, align="left", alpha=a)
            text(ctx, c, cx(2) + 20, b, 30, INK, bold=False, align="left", alpha=a)
            text(ctx, f"${amt}", cx(4) - 20, b, 30, INK, bold=False, align="right", alpha=a)
        y += h
        ctx.set_source_rgb(*GRID)
        ctx.move_to(X0, y)
        ctx.line_to(X0 + TW, y)
        ctx.stroke()
    n = len(ROWS) + 2                        # empty rows that move up from below
    while y + 5 < BOTTOM:
        if y + RH <= BOTTOM + 1:
            text(ctx, str(n), X0 + COLW[0] / 2, y + 46, 26, MUTED, alpha=hid)
        y += RH
        n += 1
        if y < BOTTOM - 5:
            ctx.set_source_rgb(*GRID)
            ctx.move_to(X0, y)
            ctx.line_to(X0 + TW, y)
            ctx.stroke()
    ctx.set_source_rgb(*GRID)
    for c in range(1, 4):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), BOTTOM)
    ctx.stroke()
    if cell > 0:
        ctx.set_source_rgba(*XLG, cell)
        ctx.set_line_width(6)
        ctx.rectangle(cx(2), hy + RH, COLW[2], RH)
        ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def menu(ctx, t, start, end):
    """City filter list: untick everything, tick Darwin, OK."""
    if not (start <= t < end):
        return
    a = ease((t - start) / 0.25)
    x, y, w, h = cx(2) + 60, Y0 + 2 * RH + 8, 470, 500
    ctx.set_source_rgba(0, 0, 0, 0.25 * a)
    rrect(ctx, x + 8, y + 10, w, h, 16)
    ctx.fill()
    ctx.set_source_rgba(0.98, 0.985, 0.99, a)
    rrect(ctx, x, y, w, h, 16)
    ctx.fill()
    ctx.set_source_rgba(0.7, 0.73, 0.78, a)
    ctx.set_line_width(2)
    rrect(ctx, x, y, w, h, 16)
    ctx.stroke()
    cleared, picked = t >= start + 0.9, t >= start + 1.7
    for i, s in enumerate(["(Select All)"] + CITIES):
        yy = y + 66 + i * 72
        on = not cleared or (picked and s == PICK)
        if picked and s == PICK:
            ctx.set_source_rgba(*TEAL, 0.25)
            rrect(ctx, x + 14, yy - 44, w - 28, 62, 10)
            ctx.fill()
        ctx.set_source_rgba(*(XLG if on else (0.6, 0.63, 0.68)), a)
        ctx.set_line_width(4)
        rrect(ctx, x + 32, yy - 32, 38, 38, 6)
        if picked and s == "(Select All)":   # Excel shows a filled box when only some are ticked
            ctx.stroke()
            ctx.set_source_rgba(*XLG, a)
            ctx.rectangle(x + 42, yy - 22, 18, 18)
            ctx.fill()
        elif on:
            ctx.fill()
            ctx.set_source_rgba(1, 1, 1, a)
            ctx.move_to(x + 41, yy - 13)
            ctx.line_to(x + 49, yy - 4)
            ctx.line_to(x + 62, yy - 23)
            ctx.stroke()
        else:
            ctx.stroke()
        text(ctx, s, x + 92, yy, 34, INK, bold=(s == PICK), align="left", alpha=a)
    ok = t >= start + 2.4
    ctx.set_source_rgba(*(TEAL if ok else XLG), a)
    rrect(ctx, x + w - 170, y + h - 82, 140, 60, 10)
    ctx.fill()
    text(ctx, "OK", x + w - 100, y + h - 40, 32, WHITE, alpha=a)


def status(ctx, t, start, s):
    a = ease((t - start) / 0.3)
    if a > 0:
        text(ctx, s, W / 2, BOTTOM + 70, 42, MUTED, alpha=a)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Excel filters in", "1 SHORTCUT", YELLOW, 0.0)
        sheet(ctx, arrows=1.0, filt=clamp((t - 1.3) / 0.6), hits=clamp((t - 0.8) / 0.3),
              alpha=0.45 + 0.55 * ease(t / 0.5))
        caption(ctx, t, "See only the rows you need", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still hunting", "ROW BY ROW?", RED, 3.0)
        sheet(ctx, scan=int(clamp((t - 3.6) / 4.2, 0, 0.999) * len(ROWS)))
        caption(ctx, t, f"Find every {PICK} order...", 3.4, 5.7, WHITE)
        caption(ctx, t, "...without missing one", 5.7, 8.0, RED)
    elif t < 16.8:
        title(ctx, t, "Click the list, press", "CTRL+SHIFT+L", TEAL, 8.0)
        off = t >= 15.4                      # second press: filters off, every row back
        sheet(ctx, arrows=(1 - clamp((t - 15.4) / 0.2)) if off else pop(clamp((t - 9.6) / 0.3)) * clamp((t - 9.6) / 0.15),
              filt=(1 - clamp((t - 15.4) / 0.6)) if off else clamp((t - 13.0) / 0.6),
              cell=clamp((t - 8.4) / 0.2) * (1 - clamp((t - 10.2) / 0.2)))
        menu(ctx, t, 10.2, 12.95)
        if 8.9 <= t < 10.2:
            keycaps(ctx, t, ["Ctrl", "Shift", "L"], 8.9, y=1410)
        if 13.4 <= t < 14.9:
            status(ctx, t, 13.4, f"{len(HIT)} of {len(ROWS)} records found")
        if t >= 14.9:
            keycaps(ctx, t, ["Ctrl", "Shift", "L"], 14.9, y=1410)
        caption(ctx, t, "Filter arrows appear", 9.6, 11.0, TEAL)
        caption(ctx, t, f"Tick only {PICK}, then OK", 11.0, 13.0, WHITE)
        caption(ctx, t, f"Just the {PICK} orders", 13.0, 14.9, TEAL)
        caption(ctx, t, "Press again: all rows back", 14.9, 16.8, YELLOW)
    elif t < 22.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.8)
        sheet(ctx)
        benefits(ctx, t, [(17.4, "Filters on and off, fast"), (18.7, "Rows are hidden, not lost"),
                          (20.0, "Filter 2 columns at once")], 16.8)
    else:
        outro(ctx, t, 22.0, "Works in Excel 2007 and later", "on Windows")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[3.6 + 0.42 * i for i in range(10)] + [9.25, 9.3, 9.35, 10.2, 11.1, 11.9, 12.6, 15.25, 15.3, 15.35],
                   whooshes=[0.0, 1.3, 3.0, 8.0, 13.0, 15.4, 16.8, 22.0],
                   pops=[9.6, 10.2, 11.9, 22.2],
                   dings=[(13.4, 1319), (17.4, 1047), (18.7, 1319), (20.0, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
