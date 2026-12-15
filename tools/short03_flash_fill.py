import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 80, 600, 72
COLW = [70, 440, 410]  # row#, Full name, First name
NAMES = ["Sarah Mitchell", "James Walker", "Priya Nair", "Tom Nguyen", "Aisha Khan", "Liam Baker", "Grace Lee"]
FIRST = [n.split()[0] for n in NAMES]


def cx(i):
    return X0 + sum(COLW[:i])


def sheet(ctx, t, typed_b2, ghost, fill_start, alpha=1.0, fx_text=""):
    ctx.push_group()
    tw = sum(COLW)
    # formula bar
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
    # selected B2 outline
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
    text(ctx, "Full name", cx(1) + 20, hy + 47, 28, INK, align="left")
    text(ctx, "First name", cx(2) + 20, hy + 47, 28, INK, align="left")
    for r, n in enumerate(NAMES):
        y = hy + RH * (r + 1) + 47
        text(ctx, n, cx(1) + 20, y, 28, INK, bold=False, align="left")
        if r == 0:
            if typed_b2:
                text(ctx, typed_b2, cx(2) + 20, y, 28, INK, bold=False, align="left")
        else:
            if fill_start is not None and t >= fill_start + (r - 1) * 0.18:
                k = clamp((t - fill_start - (r - 1) * 0.18) / 0.25)
                ctx.set_source_rgba(*GREEN, 0.25 * (1 - k))
                ctx.rectangle(cx(2), hy + RH * (r + 1), COLW[2], RH)
                ctx.fill()
                text(ctx, FIRST[r], cx(2) + 20, y, 28, INK, bold=False, align="left", scale=pop(k))
            elif ghost > 0:
                text(ctx, FIRST[r], cx(2) + 20, y, 28, GHOST, bold=False, align="left", alpha=ghost)
    # active cell box on B2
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
        title(ctx, t, "Split 500 names", "in 1 SECOND", YELLOW, 0.0)
        sheet(ctx, t, "", 0, None, ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "No formula. One shortcut.", 1.2, 3.0, YELLOW)
    elif t < 7.0:
        title(ctx, t, "Still doing it", "BY HAND?", RED, 3.0)
        w = typed("Sarah", t, 3.6, 1.0)
        sheet(ctx, t, w, 0, None, fx_text=w)
        caption(ctx, t, "Type the first one...", 4.0, 5.6, WHITE)
        caption(ctx, t, "...then 499 more?", 5.6, 7.0, RED)
    elif t < 14.0:
        title(ctx, t, "Meet", "FLASH FILL", TEAL, 7.0)
        ghost = ease((t - 8.9) / 0.3) if t < 9.6 else 0
        sheet(ctx, t, "Sarah", ghost, 9.6, fx_text="Sarah")
        if t < 9.6:
            keycaps(ctx, t, ["Ctrl", "E"], 7.8, y=1290)
        caption(ctx, t, "Excel spots the pattern", 9.6, 11.8, TEAL)
        caption(ctx, t, "Every row done", 11.8, 14.0, YELLOW)
    elif t < 20.0:
        title(ctx, t, "Use it to", "SAVE HOURS", TEAL, 14.0)
        sheet(ctx, t, "Sarah", 0, 0.0, fx_text="Sarah")
        benefits(ctx, t, [(14.6, "Split or join names"), (16.0, "Pull out emails & codes"),
                          (17.4, "No formulas to break")], 14.0)
    else:
        outro(ctx, t, 20.0, "Works in Excel 2013 and later", None)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[3.6 + 0.2 * i for i in range(5)] + [8.15, 8.2],
                   whooshes=[0.0, 3.0, 7.0, 14.0, 20.0],
                   pops=[4.0, 5.6, 8.9, 20.2],
                   dings=[(9.6 + 0.18 * i, 1047 * 2 ** (i / 12)) for i in range(0, 6, 2)]
                   + [(14.6, 1047), (16.0, 1319), (17.4, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
