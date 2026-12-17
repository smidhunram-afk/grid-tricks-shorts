import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 60, 640, 72
COLW = [60, 385, 205, 160, 150]  # row#, Full text (A), Name (B), Team (C), City (D)
DELIM = ", "
TEXTS = ["Sam Lee, Sales, Darwin", "Priya Shah, IT, Perth", "Tom Nguyen, Admin, Cairns",
         "Ella Brown, Finance, Hobart"]
EDIT_ROW, EDIT_TO = 1, "Priya Shah, IT, Darwin"  # A3 gets changed to show the split updating
FORMULA = '=TEXTSPLIT(A2,", ")'
HEADERS = ["Full text", "Name", "Team", "City"]
SELB = (0.10, 0.55, 0.30)


def split(s):
    return s.split(DELIM)  # same result as TEXTSPLIT(s, ", ")


def cx(i):
    return X0 + sum(COLW[:i])


def rowy(r):  # top of sheet row r (1-based)
    return Y0 + RH * r


def sheet(ctx, t, fx="", spill=None, edit=None, alpha=1.0):
    """spill: list of per-row reveal amounts (0..1) for the split result.
    edit: time A3 is changed (None = never)."""
    ctx.push_group()
    tw = sum(COLW)
    fy = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, tw, 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 24, fy + 48, 30, MUTED, align="left")
    text(ctx, fx, X0 + 80, fy + 48, 30, INK, align="left", mono=True)
    nrows = 1 + len(TEXTS)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, RH * (nrows + 1), 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], RH * (nrows + 1))
    ctx.fill()
    for i, L in enumerate("ABCD"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 47, 28, MUTED)
    texts = list(TEXTS)
    ek = 0.0
    if edit is not None and t >= edit:
        texts[EDIT_ROW] = EDIT_TO
        ek = clamp((t - edit) / 1.2)
        ctx.set_source_rgba(*YELLOW, 0.45 * (1 - ek))
        ctx.rectangle(cx(1), rowy(EDIT_ROW + 2), COLW[1], RH)
        ctx.rectangle(cx(4), rowy(EDIT_ROW + 2), COLW[4], RH)
        ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, nrows + 1):
        ctx.move_to(X0, rowy(r))
        ctx.line_to(X0 + tw, rowy(r))
    for c in range(1, 5):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + RH * (nrows + 1))
    ctx.stroke()
    for r in range(1, nrows + 1):
        text(ctx, str(r), X0 + COLW[0] / 2, rowy(r) + 47, 26, MUTED)
    for i, h in enumerate(HEADERS):
        text(ctx, h, cx(i + 1) + 16, rowy(1) + 47, 28, INK, align="left")
    for r, s in enumerate(texts):
        y = rowy(r + 2) + 47
        text(ctx, s, cx(1) + 16, y, 26, INK, bold=False, align="left")
        k = spill[r] if spill else 0.0
        if k > 0:
            parts = split(s)
            for j, p in enumerate(parts):
                kj = clamp(k * 3 - j)
                if kj > 0:
                    text(ctx, p, cx(j + 2) + 16, y, 26, (0.05, 0.45, 0.25), bold=True, align="left",
                         alpha=ease(kj), scale=pop(kj) if kj < 1 else 1.0)
    if spill and spill[0] > 0:
        # blue dashed outline around B2's spill range
        ctx.set_source_rgba(*BLUE, 0.9)
        ctx.set_line_width(3)
        ctx.set_dash([10, 6])
        ctx.rectangle(cx(2), rowy(2), COLW[2] + COLW[3] + COLW[4], RH)
        ctx.stroke()
        ctx.set_dash([])
    ctx.set_source_rgb(*SELB)
    ctx.set_line_width(5)
    ctx.rectangle(cx(2), rowy(2), COLW[2], RH)
    ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def typed(word, t, start, dur):
    n = int(clamp((t - start) / dur) * len(word))
    return word[:n]


def wizard(ctx, t, start):
    a = ease((t - start) / 0.3)
    if a <= 0:
        return
    tw = sum(COLW)
    y = rowy(len(TEXTS) + 2) + 30
    ctx.set_source_rgba(1, 1, 1, 0.10 * a)
    rrect(ctx, X0, y, tw, 200, 20)
    ctx.fill()
    text(ctx, "Data > Text to Columns", X0 + 30, y + 56, 34, WHITE, alpha=a, align="left")
    steps = ["Step 1 of 3", "Step 2 of 3", "Step 3 of 3"]
    for i, s in enumerate(steps):
        k = ease((t - start - 0.6 - i * 0.7) / 0.3)
        if k > 0:
            rrect(ctx, X0 + 30 + i * 300, y + 96, 270, 70, 12)
            ctx.set_source_rgba(1, 1, 1, 0.15 * k)
            ctx.fill()
            text(ctx, s, X0 + 165 + i * 300, y + 143, 30, MUTED, alpha=k)


def frame(ctx, t):
    full = [1.0] * len(TEXTS)
    if t < 3.0:
        title(ctx, t, "Split text", "IN 1 FORMULA", YELLOW, 0.0)
        sheet(ctx, t, fx=FORMULA, spill=full, alpha=ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "Names, teams, cities...", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still using", "THE WIZARD?", RED, 3.0)
        sheet(ctx, t)
        wizard(ctx, t, 3.4)
        caption(ctx, t, "3 screens of settings...", 3.6, 5.8, WHITE)
        caption(ctx, t, "...and it never updates", 5.8, 8.0, RED)
    elif t < 15.0:
        title(ctx, t, "The fast way", "TEXTSPLIT", TEAL, 8.0)
        fx = typed(FORMULA, t, 8.5, 1.5)
        spill = [clamp((t - 10.3) / 0.6)] + [clamp((t - 11.4 - 0.25 * i) / 0.6) for i in range(len(TEXTS) - 1)]
        sheet(ctx, t, fx=fx, spill=spill, edit=13.2)
        caption(ctx, t, "Split at comma + space", 8.5, 10.3, WHITE)
        caption(ctx, t, "One formula, 3 columns", 10.3, 11.4, TEAL)
        caption(ctx, t, "Fill down for every row", 11.4, 13.2, WHITE)
        caption(ctx, t, "Change the text... it updates", 13.2, 15.0, YELLOW)
    elif t < 21.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.0)
        sheet(ctx, t, fx=FORMULA, spill=full, edit=0.0)
        benefits(ctx, t, [(15.6, "No wizard, no steps"), (17.0, "Updates by itself"),
                          (18.4, "Split on any character")], 15.0)
    else:
        outro(ctx, t, 21.0, "Works in Excel 365", "and Excel for the web")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.5 + 1.5 * i / len(FORMULA) for i in range(len(FORMULA))],
                   whooshes=[0.0, 3.0, 8.0, 15.0, 21.0],
                   pops=[3.6, 4.0, 4.7, 5.4, 5.8, 11.4, 21.2],
                   dings=[(10.3, 1047), (13.2, 1319), (15.6, 1047), (17.0, 1319), (18.4, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
