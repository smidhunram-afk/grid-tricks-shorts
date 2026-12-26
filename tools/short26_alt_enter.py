import sys
from gt_engine import *
from gt_sheet import GOOD, DRED, SELB, RN

DUR = 25.5
Y0 = 600
RH1 = 92          # one-line row height
RH2 = 150         # two-line row height (Excel grows the row by itself)
CW = [230, 560]   # A Name, B Address
X0 = (W - RN - sum(CW)) / 2
DATA = [("Amy", "12 King St", "Darwin NT 0800"),
        ("Ben", "5 Bay Rd", "Cairns QLD 4870"),
        ("Chloe", "8 Hill Ave", "Hobart TAS 7000")]
L1, L2 = DATA[0][1], DATA[0][2]


def grid(ctx, cells, heights, active=None, caret=None, alpha=1.0):
    """cells[r] = [colA lines, colB lines] for sheet rows 1..n; each entry is a list of
    (text, colour) lines. heights[r] = row height. active = (c, r) with r the sheet row.
    caret = (c, r, line index) draws a blinking text cursor after that line."""
    ctx.push_group()
    xs = [X0 + RN, X0 + RN + CW[0], X0 + RN + sum(CW)]
    ys = [Y0, Y0 + RH1]
    for h in [RH1] + list(heights):
        ys.append(ys[-1] + h)
    tw, th = xs[-1] - X0, ys[-1] - Y0
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, th, 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH1)
    ctx.fill()
    ctx.rectangle(X0, Y0, RN, th)
    ctx.fill()
    for c, letter in enumerate("AB"):
        text(ctx, letter, (xs[c] + xs[c + 1]) / 2, Y0 + 57, 30, MUTED)
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for y in ys[1:-1]:
        ctx.move_to(X0, y)
        ctx.line_to(X0 + tw, y)
    for x in xs[:-1]:
        ctx.move_to(x, Y0)
        ctx.line_to(x, Y0 + th)
    ctx.stroke()
    for r, row in enumerate(cells):
        top, bot = ys[r + 1], ys[r + 2]
        text(ctx, str(r + 1), X0 + RN / 2, top + 57, 28, MUTED)
        for c, lines in enumerate(row):
            ctx.save()
            ctx.rectangle(xs[c] + 2, top, CW[c] - 4, bot - top)
            ctx.clip()
            for i, (s, col) in enumerate(lines):
                if s:
                    text(ctx, s, xs[c] + 18, top + 58 + i * 52, 36 if i == 0 else 34, col,
                         bold=(r == 0), align="left")
            ctx.restore()
    if active:
        c, r = active
        ctx.set_source_rgb(*SELB)
        ctx.set_line_width(6)
        ctx.rectangle(xs[c], ys[r], CW[c], ys[r + 1] - ys[r])
        ctx.stroke()
    if caret:
        c, r, li, s = caret
        font(ctx, 36 if li == 0 else 34, False)
        x = xs[c] + 18 + (TE(ctx, s).x_advance if s else 0) + 4
        y = ys[r] + 22 + li * 52
        ctx.set_source_rgb(*INK)
        ctx.rectangle(x, y, 4, 46)
        ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    return xs, ys


def header():
    return [[("Name", INK)], [("Address", INK)]]


def done_rows(n_done, hot=False):
    """Rows for the customers; the first n_done have finished two-line addresses."""
    rows = [header()]
    for i, (n, a, b) in enumerate(DATA):
        if i < n_done:
            col = GOOD if hot else INK
            rows.append([[(n, INK)], [(a, col), (b, col)]])
        else:
            rows.append([[(n, INK)], []])
    return rows


def blink(t):
    return int(t * 2.5) % 2 == 0


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "New line in a cell", "ALT+ENTER", YELLOW, 0.0)
        grid(ctx, done_rows(3, hot=True), [RH2] * 3, active=(1, 2),
             alpha=0.45 + 0.55 * ease(t / 0.5))
        caption(ctx, t, "Two lines, one cell", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Pressing Enter?", "WRONG CELL", RED, 3.0)
        rows = done_rows(0)
        a1 = typed(L1, t, 3.5, 1.2)
        moved = t >= 5.2
        if not moved:
            rows[1][1] = [(a1, INK)]
            grid(ctx, rows, [RH1] * 3, active=(1, 2), caret=(1, 2, 0, a1) if blink(t) else None)
        else:
            a2 = typed(L2, t, 5.6, 1.3)
            rows[1][1] = [(L1, INK)]
            rows[2][1] = [(a2, DRED)]
            grid(ctx, rows, [RH1] * 3, active=(1, 3), caret=(1, 3, 0, a2) if blink(t) and t < 7.0 else None)
        if 4.8 <= t < 5.6:
            keycaps(ctx, t, ["Enter"], 4.8, y=1380)
        caption(ctx, t, "Type the first line...", 3.4, 4.8, WHITE)
        caption(ctx, t, "...press Enter: it jumps down", 4.8, 6.4, RED)
        caption(ctx, t, "Now it's in Ben's row", 6.4, 8.0, RED)
    elif t < 16.5:
        title(ctx, t, "Instead press", "ALT+ENTER", TEAL, 8.0)
        rows = done_rows(0)
        if t < 13.4:
            a1 = typed(L1, t, 8.4, 1.2)
            if t < 10.6:
                rows[1][1] = [(a1, INK)]
                grid(ctx, rows, [RH1] * 3, active=(1, 2), caret=(1, 2, 0, a1) if blink(t) else None)
            else:
                a2 = typed(L2, t, 11.4, 1.3)
                rows[1][1] = [(L1, INK), (a2, INK)]
                grid(ctx, rows, [RH2, RH1, RH1], active=(1, 2),
                     caret=(1, 2, 1, a2) if blink(t) or t < 12.8 else None)
        elif t < 14.0:
            rows[1][1] = [(L1, GOOD), (L2, GOOD)]
            grid(ctx, rows, [RH2, RH1, RH1], active=(1, 3))
        else:
            grid(ctx, done_rows(3, hot=True), [RH2] * 3, active=(1, 4))
        if 10.0 <= t < 11.2:
            keycaps(ctx, t, ["Alt", "Enter"], 10.0, y=1380)
        caption(ctx, t, "Type the first line", 8.5, 10.0, WHITE)
        caption(ctx, t, "Press Alt+Enter", 10.0, 11.4, YELLOW)
        caption(ctx, t, "Keep typing on line 2", 11.4, 13.4, WHITE)
        caption(ctx, t, "Enter when done: one cell", 13.4, 16.5, TEAL)
    elif t < 21.5:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.5)
        grid(ctx, done_rows(3), [RH2] * 3)
        benefits(ctx, t, [(17.0, "Neat addresses"), (18.3, "Wrap Text turns on"),
                          (19.6, "Data stays in 1 cell")], 16.5)
    else:
        outro(ctx, t, 21.5, "Works in every version of Excel", "Mac: Ctrl+Option+Return")


def typed(word, t, start, dur):
    return word[:int(clamp((t - start) / dur) * len(word))]


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[3.6, 4.0, 4.4, 5.0, 5.7, 6.2, 8.5, 8.9, 9.3, 10.4, 10.5, 11.5, 12.0, 12.5, 13.4],
                   whooshes=[0.0, 3.0, 8.0, 14.0, 16.5, 21.5],
                   pops=[5.2, 10.6, 21.7],
                   dings=[(10.7, 1319), (13.5, 1175), (17.0, 1047), (18.3, 1319), (19.6, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
