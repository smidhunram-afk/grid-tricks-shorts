import sys
from gt_engine import *
from gt_sheet import *

DUR = 25.5
Y0 = 650
HEADS = ["Invoice", "Due date", "Amount", "Paid on"]
DATA = [("INV-101", "14-Jan-2027", "12,450.00", "11-Jan-2027"), ("INV-102", "22-Jan-2027", "8,300.00", "20-Jan-2027"),
        ("INV-103", "29-Jan-2027", "15,975.50", "28-Jan-2027"), ("INV-104", "05-Feb-2027", "6,120.00", "03-Feb-2027"),
        ("INV-105", "12-Feb-2027", "21,640.00", "10-Feb-2027")]
R, L = "right", "left"
NARROW = [190, 120, 110, 120]


def width(ctx, s, bold):
    font(ctx, 36, bold)
    return TE(ctx, s).x_advance


def fit(ctx):
    return [max([width(ctx, HEADS[c], True)] + [width(ctx, r[c], False) for r in DATA]) + 38 for c in range(4)]


def draw(ctx, prog, alpha=1.0, pick=(), hot=False):
    """prog[c] 0..1 = how far column c has widened from narrow to its best fit."""
    f = fit(ctx)
    cw = [n + (b - n) * ease(p) for n, b, p in zip(NARROW, f, prog)]
    rows = [[(h, INK, L if c == 0 else R, True) if width(ctx, h, True) + 36 <= cw[c] + 0.5 else (h, INK, L, True)
             for c, h in enumerate(HEADS)]]
    for r in DATA:
        row = []
        for c, s in enumerate(r):
            if c and width(ctx, s, False) + 36 > cw[c] + 0.5:      # numbers and dates that don't fit show as #
                n = int((cw[c] - 24) / width(ctx, "#", True))
                row.append(("#" * n, DRED, R, True))
            else:
                row.append((s, GOOD if c and prog[c] >= 1 and hot else INK, L if c == 0 else R, False))
        rows.append(row)
    return sheet(ctx, (W - RN - sum(cw)) / 2, Y0, cw, rows, alpha=alpha, pick=pick)


def cursor(ctx, x, y, a=1.0):
    """Column-resize cursor: vertical bar with left and right arrows."""
    for col, lw in ((WHITE, 18), (INK, 8)):
        ctx.set_source_rgba(*col, a)
        ctx.set_line_width(lw)
        ctx.move_to(x, y - 36); ctx.line_to(x, y + 36)
        ctx.move_to(x - 44, y); ctx.line_to(x + 44, y)
        for d in (-1, 1):
            ctx.move_to(x + d * 28, y - 15); ctx.line_to(x + d * 44, y); ctx.line_to(x + d * 28, y + 15)
        ctx.stroke()


def ring(ctx, x, y, t, times):
    for s in times:
        k = (t - s) / 0.35
        if 0 <= k < 1:
            ctx.set_source_rgba(*YELLOW, 1 - k)
            ctx.set_line_width(8)
            ctx.new_sub_path()
            ctx.arc(x, y, 30 + 60 * k, 0, 2 * math.pi)
            ctx.stroke()


def p(t, s):
    return clamp((t - s) / 0.35)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Excel showing", "#######?", YELLOW, 0.0)
        draw(ctx, [p(t, 1.4)] * 4, alpha=0.45 + 0.55 * ease(t / 0.5), hot=True)
        caption(ctx, t, "Fix it in 1 double-click", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Your data is fine", "TOO NARROW", RED, 3.0)
        k = 0.45 * clamp((t - 5.6) / 1.6)
        xs = draw(ctx, [0, k, 0, 0])
        if t >= 5.2:
            cursor(ctx, xs[2], Y0 + 46, clamp((t - 5.2) / 0.2))
        caption(ctx, t, "The column is just too narrow", 3.4, 5.6, WHITE)
        caption(ctx, t, "Dragging each one? Slow", 5.6, 8.0, RED)
    elif t < 16.5:
        title(ctx, t, "Double-click", "THE EDGE", TEAL, 8.0)
        if t < 11.6:
            xs = draw(ctx, [0, p(t, 9.8), 0, 0], hot=True)
            cursor(ctx, xs[2], Y0 + 46, clamp((t - 8.4) / 0.2))
            ring(ctx, xs[2], Y0 + 46, t, (9.4, 9.65))
        else:
            q = p(t, 14.1)
            sel = t >= 12.4
            xs = draw(ctx, [q, 1, q, q], hot=True, pick=(0, 1, 2, 3) if sel else ())
            if t < 13.0:
                ring(ctx, xs[0] - RN / 2, Y0 + 46, t, (12.3,))
            else:
                cursor(ctx, xs[2], Y0 + 46, clamp((t - 13.0) / 0.2))
                ring(ctx, xs[2], Y0 + 46, t, (13.7, 13.95))
            cx = xs[0] - RN
            # select-all triangle in the top-left corner
            ctx.set_source_rgb(*(SELB if sel else MUTED))
            ctx.move_to(cx + 46, Y0 + 28); ctx.line_to(cx + 46, Y0 + 64); ctx.line_to(cx + 10, Y0 + 64)
            ctx.close_path()
            ctx.fill()
        caption(ctx, t, "Right edge of the column letter", 8.5, 10.1, WHITE)
        caption(ctx, t, "It fits the longest entry", 10.1, 11.6, TEAL)
        caption(ctx, t, "All columns? Click the corner", 11.6, 13.2, YELLOW)
        caption(ctx, t, "Then double-click any edge", 13.2, 14.7, WHITE)
        caption(ctx, t, "Every column fits", 14.7, 16.5, TEAL)
    elif t < 21.5:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.5)
        draw(ctx, [1] * 4)
        benefits(ctx, t, [(17.0, "No more guessing widths"), (18.3, "Works on rows too"),
                          (19.6, "Keys: Alt, H, O, I")], 16.5)
    else:
        outro(ctx, t, 21.5, "Works in every version of Excel", "Alt keys: Windows only")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[5.6, 9.4, 9.65, 12.3, 13.7, 13.95],
                   whooshes=[0.0, 1.4, 3.0, 8.0, 9.9, 14.2, 16.5, 21.5],
                   pops=[9.8, 12.4, 14.1, 21.7],
                   dings=[(10.1, 1175), (14.5, 1319), (17.0, 1047), (18.3, 1319), (19.6, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
