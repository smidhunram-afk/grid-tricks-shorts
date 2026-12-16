import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 80, 560, 62
COLW = [70, 320, 300, 230]  # row#, Name (A), Team (B), Sales (C)
DATA = [["Ana", "North", 420], ["Ben", "South", 310], ["Cara", "North", 275],
        ["Dev", "East", 190], ["Eli", "South", 505], ["Fay", "North", 360]]
LAST = 1 + len(DATA)        # last data row (7)
LABEL_ROW = LAST + 2        # row 9: "North team" label
OUT_ROW = LAST + 3          # row 10: formula cell
TEAM = "North"
FORMULA = f'=FILTER(A2:C{LAST},B2:B{LAST}="{TEAM}")'
CHANGE_I = 3                # Dev (row 5) moves East -> North
NROWS = OUT_ROW + 3         # rows shown (enough for the 4-row result)


def data_at(changed):
    d = [r[:] for r in DATA]
    if changed:
        d[CHANGE_I][1] = TEAM
    return d


def result(changed):
    return [r for r in data_at(changed) if r[1] == TEAM]  # FILTER keeps source order


def cx(i):
    return X0 + sum(COLW[:i])


def rowy(r):  # top of sheet row r (1-based)
    return Y0 + RH * r


def sheet(ctx, t, fx_text="", typed_a10="", hl=0.0, spill=None, change=None, alpha=1.0):
    changed = change is not None and t >= change
    d = data_at(changed)
    ctx.push_group()
    tw = sum(COLW)
    fy = Y0 - 104
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, tw, 70, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 24, fy + 46, 30, MUTED, align="left")
    text(ctx, fx_text, X0 + 70, fy + 46, 25, INK, align="left", mono=True)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, RH * (NROWS + 1), 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], RH * (NROWS + 1))
    ctx.fill()
    for i, L in enumerate("ABC"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 42, 26, MUTED)
    if hl > 0:
        for i, r in enumerate(d):
            if r[1] == TEAM:
                ctx.set_source_rgba(*YELLOW, 0.35 * hl)
                ctx.rectangle(cx(1), rowy(i + 2), tw - COLW[0], RH)
                ctx.fill()
    if change is not None and t >= change:
        k = clamp((t - change) / 0.8)
        ctx.set_source_rgba(*YELLOW, 0.45 * (1 - k))
        ctx.rectangle(cx(2), rowy(CHANGE_I + 2), COLW[2], RH)
        ctx.fill()
    res = result(changed)
    if spill is not None and t >= spill:
        k = ease((t - spill) / 0.3)
        ctx.set_source_rgba(0.30, 0.55, 0.98, 0.10 * k)
        ctx.rectangle(cx(1), rowy(OUT_ROW), tw - COLW[0], RH * len(res))
        ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, NROWS + 1):
        ctx.move_to(X0, rowy(r))
        ctx.line_to(X0 + tw, rowy(r))
    for c in range(1, 4):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + RH * (NROWS + 1))
    ctx.stroke()
    for r in range(1, NROWS + 1):
        text(ctx, str(r), X0 + COLW[0] / 2, rowy(r) + 41, 24, MUTED)

    def row(vals, r, bold=False, scale=1.0):
        y = rowy(r) + 41
        text(ctx, vals[0], cx(1) + 20, y, 26, INK, bold=bold, align="left", scale=scale)
        text(ctx, vals[1], cx(2) + 20, y, 26, INK, bold=bold, align="left", scale=scale)
        v = vals[2] if isinstance(vals[2], str) else f"{vals[2]:,}"
        text(ctx, v, cx(4) - 20, y, 26, INK, bold=bold, align="right", scale=scale)

    row(["Name", "Team", "Sales"], 1, bold=True)
    for i, r in enumerate(d):
        sc = pop(clamp((t - change) / 0.4)) if (changed and i == CHANGE_I) else 1.0
        y = rowy(i + 2) + 41
        text(ctx, r[0], cx(1) + 20, y, 26, INK, bold=False, align="left")
        text(ctx, r[1], cx(2) + 20, y, 26, INK, bold=False, align="left", scale=sc)
        text(ctx, f"{r[2]:,}", cx(4) - 20, y, 26, INK, bold=False, align="right")
    text(ctx, f"{TEAM} team", cx(1) + 20, rowy(LABEL_ROW) + 41, 26, INK, align="left")
    box_w = COLW[1]
    if typed_a10:
        font(ctx, 22, False, True)
        wt = TE(ctx, typed_a10).x_advance + 30
        if wt > COLW[1]:  # text overflows into empty cells, like in Excel
            ctx.set_source_rgb(*WHITE)
            ctx.rectangle(cx(1) + 2, rowy(OUT_ROW) + 2, wt, RH - 4)
            ctx.fill()
            box_w = wt
        text(ctx, typed_a10, cx(1) + 14, rowy(OUT_ROW) + 41, 22, INK, bold=False, align="left", mono=True)
    elif spill is not None:
        for j, r in enumerate(res):
            st = spill + j * 0.18
            if changed and r[0] == DATA[CHANGE_I][0]:
                st = change + 0.3
            if t < st:
                continue
            k = clamp((t - st) / 0.25)
            ctx.set_source_rgba(*GREEN, 0.25 * (1 - k))
            ctx.rectangle(cx(1), rowy(OUT_ROW + j), tw - COLW[0], RH)
            ctx.fill()
            row(r, OUT_ROW + j, scale=pop(k))
        k = ease((t - spill) / 0.3)
        ctx.set_source_rgba(0.30, 0.55, 0.98, k)
        ctx.set_line_width(3)
        ctx.rectangle(cx(1), rowy(OUT_ROW), tw - COLW[0], RH * len(res))
        ctx.stroke()
    ctx.set_source_rgb(0.10, 0.55, 0.30)
    ctx.set_line_width(5)
    ctx.rectangle(cx(1), rowy(OUT_ROW), box_w, RH)
    ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def typed(word, t, start, dur):
    n = int(clamp((t - start) / dur) * len(word))
    return word[:n]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "A list that", "UPDATES ITSELF", YELLOW, 0.0)
        sheet(ctx, t, alpha=ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "One formula. Zero copy-paste.", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still copy-pasting", "ROWS?", RED, 3.0)
        sheet(ctx, t, hl=ease((t - 3.6) / 0.5))
        caption(ctx, t, "Find every North row...", 3.8, 6.0, WHITE)
        caption(ctx, t, "...redo it when data changes", 6.0, 8.0, RED)
    elif t < 15.0:
        title(ctx, t, "Meet", "FILTER", TEAL, 8.0)
        if t < 10.8:
            w = typed(FORMULA, t, 8.3, 1.9)
            sheet(ctx, t, fx_text=w, typed_a10=w)
            if t >= 10.2:
                keycaps(ctx, t, ["Enter"], 10.2, y=1450)
        else:
            sheet(ctx, t, fx_text=FORMULA, spill=10.8, change=12.8)
        caption(ctx, t, "Range, then the rule", 8.5, 10.8, WHITE)
        caption(ctx, t, "Only North rows spill out", 10.8, 12.8, TEAL)
        caption(ctx, t, "Change the data... it updates", 12.8, 15.0, YELLOW)
    elif t < 20.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.0)
        sheet(ctx, t, fx_text=FORMULA, spill=0.0, change=0.0)
        benefits(ctx, t, [(15.6, "Updates by itself"), (16.9, "Original data untouched"),
                          (18.2, "Add more rules with *")], 15.0)
    else:
        outro(ctx, t, 20.0, "Works in Excel 365 and Excel 2021+", None)


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        n3 = len(result(False))
        make_audio(out + ".wav", DUR,
                   clicks=[8.3 + 0.1 * i for i in range(19)] + [10.55, 10.6],
                   whooshes=[0.0, 3.0, 8.0, 15.0, 20.0],
                   pops=[3.8, 6.0, 12.8, 20.2],
                   dings=[(10.8 + 0.18 * j, 1047 * 2 ** (j * 2 / 12)) for j in range(n3)]
                   + [(13.1, 1568), (15.6, 1047), (16.9, 1319), (18.2, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
