import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 70, 650, 84
COLW = [60, 230, 210, 40, 210, 190]  # row#, A Order, B Price, C (gap), D Item, E Price
PRICES = [("Chair", 120), ("Desk", 250), ("Lamp", 45), ("Mouse", 30), ("Screen", 300)]   # D2:E6
ORDER = ["Desk ", "Mouse", " Lamp", "Chair", "Screen  ", "Desk"]                         # A2:A7, real spaces
LOOK = dict(PRICES)


def trim(s):
    return " ".join(w for w in s.split(" ") if w)


BEFORE = [LOOK.get(s) for s in ORDER]        # exact-match VLOOKUP; None = #N/A
AFTER = [LOOK.get(trim(s)) for s in ORDER]   # VLOOKUP(TRIM(A2),...)
BAD = [i for i, v in enumerate(BEFORE) if v is None]
assert all(v is not None for v in AFTER) and [ORDER[i] != trim(ORDER[i]) for i in range(len(ORDER))] == [v is None for v in BEFORE]
NROWS = 1 + len(ORDER)
REST = f",$D$2:$E${1 + len(PRICES)},2,FALSE)"
DRED = (0.80, 0.10, 0.12)
GOOD = (0.05, 0.45, 0.25)
SELB = (0.10, 0.55, 0.30)
FILL_T = 12.0


def cx(i):
    return X0 + sum(COLW[:i])


def rowy(r):
    return Y0 + RH * r


def fx_bar(ctx, segs):
    tw = sum(COLW)
    fy = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, tw, 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 20, fy + 47, 28, MUTED, align="left")
    x = X0 + 66
    for s, col in segs:
        x += text(ctx, s, x, fy + 48, 32, col, align="left", mono=True)


def sheet(ctx, t, fix=None, spaces=0.0, active=None, same=0.0, alpha=1.0):
    """fix: time the TRIM version is copied down; spaces: how visible the space markers are;
    same: outline the matching names in A2 and D3."""
    ctx.push_group()
    tw = sum(COLW)
    h = RH * (NROWS + 1)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, tw, h, 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, tw, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], h)
    ctx.fill()
    for i, L in enumerate("ABCDE"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 53, 28, MUTED)

    def prog(i):
        return 0.0 if fix is None else clamp((t - fix - 0.2 * BAD.index(i)) / 0.3)

    for i in BAD:
        ctx.set_source_rgba(1.0, 0.82, 0.84, 1 - prog(i))
        ctx.rectangle(cx(2), rowy(2 + i), COLW[2], RH)
        ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, NROWS + 1):
        ctx.move_to(X0, rowy(r))
        ctx.line_to(X0 + tw, rowy(r))
    for c in range(1, 6):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + h)
    ctx.stroke()
    for r in range(1, NROWS + 1):
        text(ctx, str(r), X0 + COLW[0] / 2, rowy(r) + 53, 26, MUTED)
    for c, s in ((1, "Order"), (4, "Item")):
        text(ctx, s, cx(c) + 20, rowy(1) + 53, 31, INK, align="left")
    for c in (3, 6):
        text(ctx, "Price", cx(c) - 20, rowy(1) + 53, 31, INK, align="right")
    for i, (n, p) in enumerate(PRICES):
        text(ctx, n, cx(4) + 20, rowy(2 + i) + 53, 31, INK, bold=False, align="left")
        text(ctx, str(p), cx(6) - 20, rowy(2 + i) + 53, 31, INK, bold=False, align="right")
    SPW = 20
    for i, s in enumerate(ORDER):
        y = rowy(2 + i)
        x = cx(1) + 20
        for ch_run in ([" "] * (len(s) - len(s.lstrip())) + [s.strip()] + [" "] * (len(s) - len(s.rstrip()))):
            if ch_run == " ":
                if spaces > 0:
                    ctx.set_source_rgba(0.96, 0.36, 0.36, 0.9 * spaces)
                    ctx.rectangle(x + 2, y + 22, SPW - 4, 42)
                    ctx.fill()
                x += SPW
            else:
                x += text(ctx, ch_run, x, y + 53, 31, INK, bold=False, align="left")
        k = prog(i) if i in BAD else 1.0
        if k <= 0:
            text(ctx, "#N/A", cx(2) + COLW[2] / 2, y + 53, 31, DRED)
        else:
            hit = i in BAD
            text(ctx, str(AFTER[i]), cx(3) - 20, y + 53, 31, GOOD if hit else INK, bold=hit,
                 align="right", scale=pop(k) if k < 1 else 1)
    if same > 0:
        ctx.set_source_rgba(*BLUE, same)
        ctx.set_line_width(6)
        d = [n for n, _ in PRICES].index(trim(ORDER[0]))
        ctx.rectangle(cx(1), rowy(2), COLW[1], RH)
        ctx.rectangle(cx(4), rowy(2 + d), COLW[4], RH)
        ctx.stroke()
    if active is not None:
        ctx.set_source_rgb(*SELB)
        ctx.set_line_width(5)
        ctx.rectangle(cx(2), rowy(active), COLW[2], RH)
        ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def lens(ctx, t, start):
    """LEN comparison cards under the sheet."""
    d = trim(ORDER[0])
    for j, (lab, n, col) in enumerate(((f"Price list: {d}", len(d), TEAL), (f"Your order: {d}", len(ORDER[0]), RED))):
        a = ease((t - start - 0.3 * j) / 0.3)
        if a <= 0:
            continue
        x = 70 + j * 480
        ctx.set_source_rgba(1, 1, 1, 0.10 * a)
        rrect(ctx, x, 1365, 460, 175, 24)
        ctx.fill()
        text(ctx, lab, x + 230, 1422, 36, WHITE, alpha=a)
        text(ctx, f"{n} characters", x + 230, 1500, 52, col, alpha=a, scale=pop((t - start - 0.3 * j) / 0.4))


def typed(word, t, start, dur):
    return word[:int(clamp((t - start) / dur) * len(word))]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Lookup says #N/A?", "HIDDEN SPACES", YELLOW, 0.0)
        sheet(ctx, t, spaces=ease((t - 0.9) / 0.4), alpha=0.45 + 0.55 * ease(t / 0.5))
        caption(ctx, t, "You can't see them", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "The name is there", "STILL #N/A", RED, 3.0)
        fx_bar(ctx, [("=VLOOKUP(A2" + REST, INK)])
        sheet(ctx, t, active=2, same=ease((t - 3.5) / 0.3) if t < 5.6 else 0, spaces=ease((t - 5.6) / 0.3))
        if t >= 5.6:
            lens(ctx, t, 5.6)
        caption(ctx, t, "They look the same", 3.4, 5.6, WHITE)
        caption(ctx, t, "One has an extra space", 5.6, 8.0, RED)
    elif t < 15.5:
        title(ctx, t, "Clean it with", "TRIM", TEAL, 8.0)
        a = typed("TRIM(", t, 8.9, 0.8)
        b = typed(")", t, 10.4, 0.1)
        fx_bar(ctx, [("=VLOOKUP(", INK), (a, BLUE), ("A2", INK), (b, BLUE), (REST, INK)])
        sheet(ctx, t, fix=FILL_T, active=2, spaces=1 - ease((t - FILL_T) / 0.6))
        caption(ctx, t, "Put TRIM( ) around A2", 8.4, 11.6, WHITE)
        caption(ctx, t, "Copy it down", 11.6, 13.2, WHITE)
        caption(ctx, t, "Every price is found", 13.2, 15.5, TEAL)
    elif t < 21.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.5)
        sheet(ctx, t, fix=0.0)
        benefits(ctx, t, [(16.1, "No retyping names"), (17.5, "Cuts all extra spaces"),
                          (18.9, "Works in XLOOKUP too")], 15.5)
    else:
        outro(ctx, t, 21.0, "TRIM works in every Excel version", "and Google Sheets")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.9 + 0.16 * i for i in range(5)] + [10.4],
                   whooshes=[0.0, 3.0, 8.0, 15.5, 21.0],
                   pops=[0.9, 3.5, 5.6, 5.9, 11.6, 21.2],
                   dings=[(FILL_T + 0.2 * j, 1047 * 2 ** (j * 4 / 12)) for j in range(len(BAD))]
                   + [(16.1, 1047), (17.5, 1319), (18.9, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
