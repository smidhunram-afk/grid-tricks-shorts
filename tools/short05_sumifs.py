import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 80, 600, 72
COLW = [70, 320, 260, 270]  # row#, Supplier (A), Month (B), Amount (C)
ROWS = [("Alpha", "Jan", 420), ("Bright", "Jan", 150), ("Alpha", "Feb", 310), ("Alpha", "Jan", 275),
        ("Coast", "Jan", 90), ("Bright", "Feb", 205), ("Alpha", "Jan", 130), ("Coast", "Feb", 60)]
WHO, WHEN = "Alpha", "Jan"
LAST = 1 + len(ROWS)
FORMULA = f'=SUMIFS(C2:C{LAST},A2:A{LAST},"{WHO}",B2:B{LAST},"{WHEN}")'
MATCH = [i for i, (s, m, _) in enumerate(ROWS) if s == WHO and m == WHEN]
TOTAL = sum(ROWS[i][2] for i in MATCH)
HEADERS = ["Supplier", "Month", "Amount"]


def cx(i):
    return X0 + sum(COLW[:i])


def sheet(ctx, t, fx_text="", match=0.0, result=None, alpha=1.0):
    ctx.push_group()
    tw = sum(COLW)
    fy = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, tw, 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 24, fy + 48, 30, MUTED, align="left")
    text(ctx, fx_text, X0 + 70, fy + 48, 25, INK, align="left", mono=True)
    nrows = 1 + len(ROWS)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, RH * (nrows + 1), 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], RH * (nrows + 1))
    ctx.fill()
    for i, L in enumerate("ABC"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 47, 28, MUTED)
    hy = Y0 + RH
    if match > 0:
        for j, i in enumerate(MATCH):
            k = clamp(match * len(MATCH) - j)
            ctx.set_source_rgba(*GREEN, 0.30 * k)
            ctx.rectangle(cx(1), hy + RH * (i + 1), tw - COLW[0], RH)
            ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, nrows + 1):
        ctx.move_to(X0, Y0 + RH * r)
        ctx.line_to(X0 + tw, Y0 + RH * r)
    for c in range(1, 4):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + RH * (nrows + 1))
    ctx.stroke()
    for r in range(nrows):
        text(ctx, str(r + 1), X0 + COLW[0] / 2, hy + RH * r + 47, 26, MUTED)
    text(ctx, HEADERS[0], cx(1) + 20, hy + 47, 28, INK, align="left")
    text(ctx, HEADERS[1], cx(2) + 20, hy + 47, 28, INK, align="left")
    text(ctx, HEADERS[2], cx(4) - 20, hy + 47, 28, INK, align="right")
    for r, (s, m, a) in enumerate(ROWS):
        y = hy + RH * (r + 1) + 47
        text(ctx, s, cx(1) + 20, y, 28, INK, bold=False, align="left")
        text(ctx, m, cx(2) + 20, y, 28, INK, bold=False, align="left")
        text(ctx, f"{a:,}", cx(4) - 20, y, 28, INK, bold=False, align="right")
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    # result card under the sheet
    if result is not None:
        k = ease(result)
        by = Y0 + RH * (nrows + 1) + 40
        ctx.set_source_rgba(1, 1, 1, 0.10 * k)
        rrect(ctx, X0, by, tw, 110, 18)
        ctx.fill()
        text(ctx, f"{WHO} in {WHEN}:", X0 + 40, by + 72, 44, WHITE, align="left", alpha=k)
        text(ctx, f"{TOTAL:,}", X0 + tw - 40, by + 74, 60, TEAL, align="right", alpha=k, scale=pop(result))


def typed(word, t, start, dur):
    n = int(clamp((t - start) / dur) * len(word))
    return word[:n]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Total by supplier", "AND MONTH", YELLOW, 0.0)
        sheet(ctx, t, alpha=ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "One formula. Two conditions.", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still adding", "BY HAND?", RED, 3.0)
        n_picked = int(clamp((t - 3.8) / 2.4) * len(MATCH) + 0.001)
        sheet(ctx, t, fx_text="=" + "+".join(f"C{MATCH[j] + 2}" for j in range(n_picked)) if n_picked else "",
              match=n_picked / len(MATCH))
        caption(ctx, t, "Hunt for every Alpha + Jan...", 3.6, 6.0, WHITE)
        caption(ctx, t, "...then redo it next month", 6.0, 8.0, RED)
    elif t < 15.0:
        title(ctx, t, "Meet", "SUMIFS", TEAL, 8.0)
        w = typed(FORMULA, t, 8.3, 2.2)
        m = clamp((t - 11.0) / 0.9)
        sheet(ctx, t, fx_text=w, match=m, result=clamp((t - 12.0) / 0.5) if t >= 12.0 else None)
        if 10.5 <= t < 11.2:
            keycaps(ctx, t, ["Enter"], 10.5, y=1440)
        caption(ctx, t, "Sum range first, then each rule", 8.5, 11.0, WHITE)
        caption(ctx, t, "Only matching rows count", 11.0, 13.0, TEAL)
        caption(ctx, t, "Done in one cell", 13.0, 15.0, YELLOW)
    elif t < 20.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.0)
        sheet(ctx, t, fx_text=FORMULA, match=1.0, result=1.0)
        benefits(ctx, t, [(15.6, "Add more conditions"), (16.9, "Updates when data changes"),
                          (18.2, "Works with dates too")], 15.0)
    else:
        outro(ctx, t, 20.0, "Works in Excel 2007 and later", None)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.3 + 0.1 * i for i in range(22)] + [10.85, 10.9],
                   whooshes=[0.0, 3.0, 8.0, 15.0, 20.0],
                   pops=[3.6, 6.0, 20.2] + [3.8 + 2.4 * (j + 1) / len(MATCH) for j in range(len(MATCH))],
                   dings=[(11.0 + 0.9 * j / len(MATCH), 1047 * 2 ** (j * 2 / 12)) for j in range(len(MATCH))]
                   + [(12.0, 1568), (15.6, 1047), (16.9, 1319), (18.2, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
