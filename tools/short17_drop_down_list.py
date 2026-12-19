import sys
from gt_engine import *

DUR = 26.5
X0, Y0, RH = 110, 520, 74
COLW = [70, 400, 390]                   # row#, Invoice (A), Status (B)
TW = sum(COLW)
INV = ["INV-201", "INV-202", "INV-203", "INV-204", "INV-205", "INV-206"]
MESSY = ["Paid", "Payed", "Unpaid", "Piad", "Paid", "Un-paid"]
CLEAN = ["Paid", "Paid", "Unpaid", "Paid", "Paid", "Unpaid"]
LIST = ["Paid", "Unpaid", "On hold"]
LAST = 1 + len(INV)
COUNT = f'=COUNTIF(B2:B{LAST},"Paid")'


def countif(vals, s):                   # COUNTIF with plain text: whole cell, any case
    return sum(v.lower() == s.lower() for v in vals)


BAD = [i for i, v in enumerate(MESSY) if v not in LIST]
XLG = (0.10, 0.50, 0.28)
SELB = (0.30, 0.55, 0.98)
BOTTOM = Y0 + RH * (LAST + 1)


def cx(i):
    return X0 + sum(COLW[:i])


def rowy(r):
    return Y0 + RH * r


def sheet(ctx, vals, bad=0.0, sel=0.0, active=None, arrow=False, fresh=None, alpha=1.0):
    """active = 1-based sheet row with the cursor in column B; fresh = {index: 0-1 pop}."""
    ctx.push_group()
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, TW, BOTTOM - Y0, 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, TW, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], BOTTOM - Y0)
    ctx.fill()
    ctx.set_source_rgb(0.88, 0.93, 1.0)
    ctx.rectangle(cx(1), rowy(1), TW - COLW[0], RH)
    ctx.fill()
    for i in BAD:
        if bad > 0:
            ctx.set_source_rgba(1.0, 0.80, 0.82, bad)
            ctx.rectangle(cx(2), rowy(i + 2), COLW[2], RH)
            ctx.fill()
    if sel > 0:
        ctx.set_source_rgba(*SELB, 0.15 * sel)
        ctx.rectangle(cx(2), rowy(2), COLW[2], RH * len(INV))
        ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, LAST + 1):
        ctx.move_to(X0, rowy(r))
        ctx.line_to(X0 + TW, rowy(r))
    for c in (1, 2):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), BOTTOM)
    ctx.stroke()
    for i, L in enumerate("AB"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 48, 28, MUTED)
        text(ctx, ["Invoice", "Status"][i], cx(i + 1) + 22, rowy(1) + 49, 32, INK, align="left")
    for r in range(1, LAST + 1):
        text(ctx, str(r), X0 + COLW[0] / 2, rowy(r) + 48, 26, MUTED)
    for i, (n, v) in enumerate(zip(INV, vals)):
        text(ctx, n, cx(1) + 22, rowy(i + 2) + 49, 32, INK, bold=False, align="left")
        k = (fresh or {}).get(i)
        text(ctx, v, cx(2) + 22, rowy(i + 2) + 49, 32, XLG if k is not None else INK, bold=k is not None,
             align="left", scale=pop(k) if k is not None else 1.0)
    if sel > 0:
        ctx.set_source_rgba(*XLG, sel)
        ctx.set_line_width(6)
        ctx.rectangle(cx(2), rowy(2), COLW[2], RH * len(INV))
        ctx.stroke()
    if active:
        ctx.set_source_rgb(*XLG)
        ctx.set_line_width(6)
        ctx.rectangle(cx(2), rowy(active), COLW[2], RH)
        ctx.stroke()
        if arrow:                            # Excel puts the arrow just right of the cell
            x, y = X0 + TW + 6, rowy(active) + 8
            ctx.set_source_rgb(0.93, 0.94, 0.96)
            rrect(ctx, x, y, 58, 58, 8)
            ctx.fill()
            ctx.set_source_rgb(*INK)
            ctx.move_to(x + 16, y + 22)
            ctx.line_to(x + 42, y + 22)
            ctx.line_to(x + 29, y + 38)
            ctx.close_path()
            ctx.fill()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def options(ctx, t, start, row, pick):
    """The open drop-down under a cell."""
    a = ease((t - start) / 0.2)
    x, y, w, rh = cx(2), rowy(row + 1) + 4, COLW[2], 66
    ctx.set_source_rgba(1, 1, 1, a)
    ctx.rectangle(x, y, w, rh * len(LIST))
    ctx.fill()
    ctx.set_source_rgba(0.45, 0.48, 0.54, a)
    ctx.set_line_width(3)
    ctx.rectangle(x, y, w, rh * len(LIST))
    ctx.stroke()
    for i, s in enumerate(LIST):
        on = t > start + 0.45 and s == pick
        if on:
            ctx.set_source_rgb(*BLUE)
            ctx.rectangle(x + 2, y + rh * i + 2, w - 4, rh - 4)
            ctx.fill()
        text(ctx, s, x + 22, y + rh * i + 45, 32, WHITE if on else INK, bold=False, align="left", alpha=a)


def count_card(ctx, t, start, vals, color):
    a = ease((t - start) / 0.3)
    if a <= 0:
        return
    y = BOTTOM + 50
    ctx.set_source_rgba(1, 1, 1, 0.10 * a)
    rrect(ctx, X0, y, TW, 190, 20)
    ctx.fill()
    text(ctx, COUNT, W / 2, y + 66, 38, WHITE, mono=True, alpha=a)
    k = clamp((t - start - 0.4) / 0.4)
    if k > 0:
        text(ctx, f"= {countif(vals, 'Paid')}", W / 2, y + 152, 68, color, scale=pop(k))


def dialog(ctx, t, start):
    a = ease((t - start) / 0.3)
    if a <= 0:
        return
    x, y, w, h = X0, BOTTOM + 34, TW, 400
    ctx.set_source_rgba(0.97, 0.98, 0.99, a)
    rrect(ctx, x, y, w, h, 18)
    ctx.fill()
    text(ctx, "Data  >  Data Validation", x + 34, y + 60, 36, XLG, alpha=a, align="left")
    src = ",".join(LIST)
    n = int(clamp((t - start - 1.5) / 1.2) * len(src))
    for lab, yy, val in (("Allow:", y + 100, "List" if t > start + 0.8 else "Any value"),
                         ("Source:", y + 200, src[:n])):
        text(ctx, lab, x + 34, yy + 48, 34, INK, alpha=a, align="left", bold=False)
        ctx.set_source_rgba(1, 1, 1, a)
        rrect(ctx, x + 190, yy, w - 230, 72, 8)
        ctx.fill()
        ctx.set_source_rgba(0.62, 0.66, 0.72, a)
        ctx.set_line_width(3)
        rrect(ctx, x + 190, yy, w - 230, 72, 8)
        ctx.stroke()
        text(ctx, val, x + 212, yy + 49, 36, INK, alpha=a, align="left")
    ctx.set_source_rgba(*(TEAL if t > start + 3.0 else XLG), a)
    rrect(ctx, x + w - 190, y + 306, 150, 66, 12)
    ctx.fill()
    text(ctx, "OK", x + w - 115, y + 351, 34, WHITE, alpha=a)


def error_box(ctx, t, start):
    a = ease((t - start) / 0.25)
    if a <= 0:
        return
    x, y, w = X0, BOTTOM + 50, TW
    ctx.set_source_rgba(0.97, 0.98, 0.99, a)
    rrect(ctx, x, y, w, 220, 18)
    ctx.fill()
    ctx.set_source_rgba(*RED, a)
    ctx.new_path()
    ctx.arc(x + 80, y + 105, 42, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(1, 1, 1, a)
    ctx.set_line_width(9)
    for s in (-1, 1):
        ctx.move_to(x + 64, y + 105 - 16 * s)
        ctx.line_to(x + 96, y + 105 + 16 * s)
    ctx.stroke()
    for i, s in enumerate(["This value doesn't match the data", "validation restrictions defined", "for this cell."]):
        text(ctx, s, x + 150, y + 72 + i * 50, 34, INK, bold=False, align="left", alpha=a)


# new way: re-pick the three bad cells from the list
PICKS = [(12.6, BAD[0]), (13.7, BAD[1]), (14.4, BAD[2])]


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Add a drop-down", "IN EXCEL", YELLOW, 0.0)
        sheet(ctx, CLEAN, active=3, arrow=True, alpha=0.5 + 0.5 * ease(t / 0.5))
        if t > 0.9:
            options(ctx, t, 0.9, 3, "Paid")
        caption(ctx, t, "No more typos in your list", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Typing it by hand?", "TYPOS", RED, 3.0)
        sheet(ctx, MESSY, bad=clamp((t - 4.2) / 0.3))
        count_card(ctx, t, 5.4, MESSY, RED)
        caption(ctx, t, "Payed? Piad? Un-paid?", 3.5, 5.7, WHITE)
        caption(ctx, t, f"{countif(CLEAN, 'Paid')} are paid. Excel counts {countif(MESSY, 'Paid')}", 5.7, 8.0, RED)
    elif t < 17.4:
        title(ctx, t, "Data Validation:", "MAKE A LIST", TEAL, 8.0)
        vals = [CLEAN[i] if any(i == p and t >= s + 0.75 for s, p in PICKS) else MESSY[i] for i in range(len(INV))]
        fresh = {p: clamp((t - s - 0.75) / 0.4) for s, p in PICKS if t >= s + 0.75}
        cur = [(s, p) for s, p in PICKS if s <= t]
        s0, p0 = cur[-1] if cur else (None, None)
        typing = t >= 15.4
        if typing:                           # try a typo again: Excel refuses it
            vals[-1] = "Paidd"[:int(clamp((t - 15.4) / 0.5) * 5)]
            fresh.pop(len(INV) - 1, None)
        sheet(ctx, vals, sel=clamp((t - 8.4) / 0.2) if t < 12.5 else 0,
              active=LAST if typing else (p0 + 2 if cur else None), arrow=True, fresh=fresh)
        if cur and not typing and t < s0 + 0.75:
            options(ctx, t, s0 + 0.05, p0 + 2, CLEAN[p0])
        if 8.9 <= t < 12.4:
            dialog(ctx, t, 8.9)
        error_box(ctx, t, 16.0)
        caption(ctx, t, "Allow: List. Type your options", 9.3, 12.5, WHITE)
        caption(ctx, t, "Now just pick", 12.6, 15.4, TEAL)
        caption(ctx, t, "Typos get blocked", 15.6, 17.4, YELLOW)
    elif t < 22.5:
        title(ctx, t, "Why it's", "BETTER", TEAL, 17.4)
        sheet(ctx, CLEAN)
        benefits(ctx, t, [(18.0, "Same spelling every time"), (19.3, "Counts and filters work"),
                          (20.6, "Alt + Down opens the list")], 17.4)
    else:
        outro(ctx, t, 22.5, "Works in Excel 2007 and later", "(Alt + Down is for Windows)")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.4, 9.7, 11.9] + [10.4 + 0.065 * i for i in range(18)]
                   + [s + 0.6 for s, _ in PICKS] + [15.45 + 0.1 * i for i in range(5)],
                   whooshes=[0.0, 3.0, 8.0, 17.4, 22.5],
                   pops=[0.9, 4.2, 5.8, 8.9, 12.6, 16.0, 22.7],
                   dings=[(s + 0.75, 1047 * 2 ** (i * 2 / 12)) for i, (s, _) in enumerate(PICKS)]
                   + [(18.0, 1047), (19.3, 1319), (20.6, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
