import sys
from gt_engine import *

DUR = 25.5
X0, Y0, RH = 80, 520, 70
NUMW, NAMEW, DW = 70, 238, 153          # row numbers, column A, each column B-I
TW = NUMW + NAMEW + DW * 4              # 4 of the 8 right-hand columns fit on screen
VIS = 9                                 # rows visible under the column letters
BOTTOM = Y0 + RH * (VIS + 1)
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
NAMES = ["Ava", "Ben", "Chloe", "Dev", "Emma", "Finn", "Grace", "Hugo", "Isla", "Jack", "Kira", "Liam",
         "Maya", "Noah", "Olive", "Priya", "Quinn", "Ravi", "Sara", "Tom", "Uma", "Vic", "Wren", "Zane"]
OPTS = [7.5, 8.0, 6.0, 4.0, 7.0, 5.5, 0.0]
_rng = np.random.default_rng(15)
HOURS = [[OPTS[int(k)] for k in _rng.integers(0, 7, 7)] for _ in NAMES]
HEADERS = ["Name"] + DAYS + ["Total"]
DATA = [[n] + [f"{h:.1f}" for h in hs] + [f"{sum(hs):.1f}"] for n, hs in zip(NAMES, HOURS)]
SEL = (0.10, 0.50, 0.28)


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def sheet(ctx, sy=0.0, sx=0.0, freeze=0.0, sel=0.0, ring=None, glow_r=0.0, glow_c=0.0, alpha=1.0):
    """sy/sx = scroll in rows/columns. freeze > 0 pins row 1 and column A."""
    ctx.push_group()
    ctx.save()
    rrect(ctx, X0, Y0, TW, BOTTOM - Y0, 12)
    ctx.clip()
    ctx.set_source_rgb(*WHITE)
    ctx.paint()
    frozen = freeze > 0
    gx, gy = X0 + NUMW, Y0 + RH             # top-left of the cell area

    def colx(c):
        if frozen:
            return gx if c == 0 else gx + NAMEW + DW * (c - 1 - sx)
        return gx + (0 if c == 0 else NAMEW + DW * (c - 1))

    def rowy(r):                            # r = 1-based sheet row
        return gy if (frozen and r == 1) else gy + RH * (r - 1 - sy)

    def cells(rows, cols):
        for r in rows:
            y = rowy(r)
            if y > BOTTOM or y < Y0:
                continue
            for c in cols:
                x, w = colx(c), NAMEW if c == 0 else DW
                if x > X0 + TW or x + w < X0:
                    continue
                ctx.set_source_rgb(*((0.88, 0.93, 1.0) if r == 1 else WHITE))
                ctx.rectangle(x, y, w, RH)
                ctx.fill()
                g = max(glow_r if r == 1 else 0, glow_c if c == 0 else 0)
                if g > 0:
                    ctx.set_source_rgba(*YELLOW, 0.45 * g)
                    ctx.rectangle(x, y, w, RH)
                    ctx.fill()
                ctx.set_source_rgb(*GRID)
                ctx.set_line_width(2)
                ctx.rectangle(x, y, w, RH)
                ctx.stroke()
                if r <= len(DATA) + 1:
                    s = HEADERS[c] if r == 1 else DATA[r - 2][c]
                    b = r == 1 or c == 8
                    if c == 0:
                        text(ctx, s, x + 20, y + 46, 30, INK, bold=b, align="left")
                    else:
                        text(ctx, s, x + w - 22, y + 46, 30, INK, bold=b, align="right")

    def region(x, y, w, h, rows, cols):
        ctx.save()
        ctx.rectangle(x, y, w, h)
        ctx.clip()
        cells(rows, cols)
        ctx.restore()

    allr, allc = range(1, 30), range(0, 9)
    if frozen:
        cxl, cyt = gx + NAMEW, gy + RH
        region(cxl, cyt, X0 + TW - cxl, BOTTOM - cyt, range(2, 30), range(1, 9))
        region(cxl, gy, X0 + TW - cxl, RH, [1], range(1, 9))
        region(gx, cyt, NAMEW, BOTTOM - cyt, range(2, 30), [0])
        region(gx, gy, NAMEW, RH, [1], [0])
    else:
        region(gx, gy, X0 + TW - gx, BOTTOM - gy, allr, allc)
    # column letters and row numbers
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, TW, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, NUMW, BOTTOM - Y0)
    ctx.fill()
    ctx.save()
    ctx.rectangle(gx + (NAMEW if frozen else 0), Y0, TW, RH)
    ctx.clip()
    for c in range(0 if not frozen else 1, 9):
        text(ctx, "ABCDEFGHI"[c], colx(c) + (NAMEW if c == 0 else DW) / 2, Y0 + 46, 28, MUTED)
    ctx.restore()
    if frozen:
        text(ctx, "A", gx + NAMEW / 2, Y0 + 46, 28, MUTED)
        text(ctx, "1", X0 + NUMW / 2, gy + 46, 26, MUTED)
    ctx.save()
    ctx.rectangle(X0, gy + (RH if frozen else 0), NUMW, BOTTOM)
    ctx.clip()
    for r in range(2 if frozen else 1, 30):
        if rowy(r) < BOTTOM:
            text(ctx, str(r), X0 + NUMW / 2, rowy(r) + 46, 26, MUTED)
    ctx.restore()
    if frozen:                              # the freeze lines
        ctx.set_source_rgba(0.25, 0.28, 0.33, freeze)
        ctx.set_line_width(5)
        ctx.move_to(X0, gy + RH)
        ctx.line_to(X0 + TW * freeze, gy + RH)
        ctx.move_to(gx + NAMEW, Y0)
        ctx.line_to(gx + NAMEW, Y0 + (BOTTOM - Y0) * freeze)
        ctx.stroke()
    if sel > 0:                             # cell B2
        ctx.set_source_rgba(*SEL, sel)
        ctx.set_line_width(7)
        ctx.rectangle(colx(1), rowy(2), DW, RH)
        ctx.stroke()
    if ring:
        r, c, k = ring
        ctx.set_source_rgba(*RED, k)
        ctx.set_line_width(7)
        ctx.rectangle(colx(c), rowy(r), DW, RH)
        ctx.stroke()
    ctx.restore()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def menu(ctx, t, start, end):
    """View tab > Freeze Panes menu."""
    if not (start <= t < end):
        return
    a = ease((t - start) / 0.3) * (1 - ease((t - end + 0.2) / 0.2))
    x, y, w = 190, 1250, 700
    ctx.set_source_rgba(0.97, 0.98, 0.99, a)
    rrect(ctx, x, y, w, 290, 18)
    ctx.fill()
    text(ctx, "View  >  Freeze Panes", x + 34, y + 56, 36, SEL, alpha=a, align="left")
    pick = clamp((t - start - 0.8) / 0.2)
    if pick > 0:
        ctx.set_source_rgba(*TEAL, 0.35 * pick * a)
        rrect(ctx, x + 18, y + 80, w - 36, 62, 10)
        ctx.fill()
    for i, s in enumerate(["Freeze Panes", "Freeze Top Row", "Freeze First Column"]):
        text(ctx, s, x + 44, y + 123 + 64 * i, 34, INK, bold=(i == 0), alpha=a, align="left")


TUE = DATA[15 - 2][2]                       # row 15, column C


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Lost your headers?", "FREEZE THEM", YELLOW, 0.0)
        sheet(ctx, sy=12 * smooth((t - 0.5) / 2.2), freeze=1.0, glow_r=1.0, alpha=0.45 + 0.55 * ease(t / 0.5))
        caption(ctx, t, "They stay while you scroll", 0.9, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Scroll down and...", "HEADERS GONE", RED, 3.0)
        sheet(ctx, sy=11 * smooth((t - 3.4) / 1.8), ring=(15, 2, clamp((t - 5.6) / 0.2)) if t > 5.6 else None)
        caption(ctx, t, "Row 1 slides away", 3.5, 5.6, WHITE)
        caption(ctx, t, f"{TUE} hours... on which day?", 5.6, 8.0, RED)
    elif t < 16.0:
        title(ctx, t, "Click B2, then", "FREEZE PANES", TEAL, 8.0)
        sheet(ctx, sy=13 * smooth((t - 12.0) / 1.7), sx=4 * smooth((t - 14.0) / 1.2),
              freeze=ease((t - 11.3) / 0.5) if t > 11.3 else 0.0,
              sel=clamp((t - 8.5) / 0.2) * (1 - clamp((t - 11.8) / 0.2)),
              glow_r=clamp((t - 11.9) / 0.3) * (1 - clamp((t - 13.8) / 0.2)), glow_c=clamp((t - 13.9) / 0.2))
        menu(ctx, t, 9.6, 11.5)
        caption(ctx, t, "Under headers, right of names", 8.4, 9.8, WHITE)
        caption(ctx, t, "View tab, Freeze Panes", 9.8, 11.8, WHITE)
        caption(ctx, t, "Scroll down: days stay", 11.8, 13.8, TEAL)
        caption(ctx, t, "Scroll right: names stay", 13.8, 16.0, YELLOW)
    elif t < 21.5:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.0)
        sheet(ctx, sy=13, sx=4, freeze=1.0)
        benefits(ctx, t, [(16.6, "Headers always in view"), (18.0, "Or just Freeze Top Row"),
                          (19.4, "Undo with Unfreeze Panes")], 16.0)
    else:
        outro(ctx, t, 21.5, "Works in Excel 2007 and later", "on Windows and Mac")


if __name__ == "__main__":
    out = sys.argv[1]
    for hs, row in zip(HOURS, DATA):
        assert float(row[8]) == sum(hs)
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.5, 9.6, 10.4] + [3.6 + 0.13 * i for i in range(11)] + [12.2 + 0.12 * i for i in range(11)],
                   whooshes=[0.0, 3.0, 8.0, 14.2, 16.0, 21.5],
                   pops=[5.6, 9.6, 11.3, 21.7],
                   dings=[(11.4, 1319), (16.6, 1047), (18.0, 1319), (19.4, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
