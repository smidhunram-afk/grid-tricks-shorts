import sys
from gt_engine import *
from gt_sheet import *

DUR = 25.5
Y0 = 600
NAMES = ["Amy", "Ben", "Chloe", "Dev", "Ella", "Finn", "Gus", "Hana", "Ivy", "Jack", "Kai"]
LAST = 1001                        # header in row 1, 1,000 orders in rows 2-1001


def row_vals(r):
    """Values in sheet row r (2..1001): order number, customer, amount."""
    return 10000 + r - 1, NAMES[(r * 7) % len(NAMES)], (r * 37) % 90 * 5 + 25


assert row_vals(2)[0] == 10001 and row_vals(LAST)[0] == 11000
assert LAST - 1 == 1000
CW = [230, 250, 230]               # A Order, B Customer, C Amount
X0 = (W - RN - sum(CW)) / 2
VIS = 8                            # rows on screen
R, L = "right", "left"


def grid(ctx, top, active=None, alpha=1.0, sel_to=None):
    """Draw sheet rows top..top+VIS-1. active = sheet row of the active cell in column A."""
    nums = list(range(top, top + VIS))
    rows = []
    for r in nums:
        if r == 1:
            rows.append([("Order", INK, L, True), ("Customer", INK, L, True), ("Amount", INK, R, True)])
        elif r <= LAST:
            o, n, a = row_vals(r)
            rows.append([(str(o), INK, L, False), (n, INK, L, False), (f"{a:,}", INK, R, False)])
        else:
            rows.append([None, None, None])
    box = None
    if sel_to is not None:
        a0 = max(active, top) - top + 1
        a1 = min(sel_to, top + VIS - 1) - top + 1
        box = (0, a0, 0, a1)
    elif active is not None and top <= active < top + VIS:
        box = (0, active - top + 1, 0, active - top + 1)
    return sheet(ctx, X0, Y0, CW, rows, active=box, alpha=alpha, rownums=nums)


def cellname(ctx, s):
    """Name box above the grid showing the active cell."""
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0 - 110, 230, 74, 12)
    ctx.fill()
    text(ctx, s, X0 + 115, Y0 - 58, 40, INK, mono=True)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Jump to the last row", "INSTANTLY", YELLOW, 0.0)
        if t < 1.5:
            grid(ctx, 1, active=2, alpha=0.45 + 0.55 * ease(t / 0.5))
            cellname(ctx, "A2")
        else:
            grid(ctx, LAST - VIS + 2, active=LAST)
            cellname(ctx, f"A{LAST}")
        caption(ctx, t, "Even with 1,000 rows", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Scrolling down?", "SLOW", RED, 3.0)
        k = clamp((t - 3.6) / 4.4)
        top = 1 + int(k * k * 170)                 # scroll picks up speed but is still nowhere near row 1001
        grid(ctx, top, active=2)
        cellname(ctx, "A2")
        caption(ctx, t, "Scroll... scroll... scroll...", 3.4, 5.8, WHITE)
        caption(ctx, t, "Still not at the bottom", 5.8, 8.0, RED)
    elif t < 16.5:
        title(ctx, t, "Press", "CTRL + DOWN", TEAL, 8.0)
        if t < 10.8:
            grid(ctx, 1, active=2)
            cellname(ctx, "A2")
        elif t < 13.6:
            grid(ctx, LAST - VIS + 2, active=LAST)
            cellname(ctx, f"A{LAST}")
        else:
            grid(ctx, 1, active=2, sel_to=LAST if t >= 14.9 else None)
            cellname(ctx, "A2")
        if 9.6 <= t < 11.6:
            keycaps(ctx, t, ["Ctrl", "Down"], 9.6, y=1448)
        if 14.3 <= t < 16.5:
            keycaps(ctx, t, ["Ctrl", "Shift", "Down"], 14.3, y=1448)
        caption(ctx, t, "Click a cell in your data", 8.4, 9.6, WHITE)
        caption(ctx, t, "Press Ctrl + Down arrow", 9.6, 10.8, YELLOW)
        caption(ctx, t, "Straight to row 1,001", 10.8, 12.4, TEAL)
        caption(ctx, t, "Ctrl + Up goes back to the top", 12.4, 14.3, WHITE)
        caption(ctx, t, "Add Shift to select it all", 14.3, 16.5, YELLOW)
    elif t < 21.5:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.5)
        grid(ctx, LAST - VIS + 2, active=LAST)
        benefits(ctx, t, [(17.0, "No more scrolling"), (18.3, "Works with Left/Right"),
                          (19.6, "Stops before any gap")], 16.5)
    else:
        outro(ctx, t, 21.5, "Works in every version of Excel", "Mac: Cmd + Arrow keys")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.6, 9.95, 10.05, 14.65, 14.75],
                   whooshes=[0.0, 1.5, 3.0, 3.6, 8.0, 10.8, 13.6, 16.5, 21.5],
                   pops=[10.8, 14.9, 21.7],
                   dings=[(10.9, 1319), (13.7, 1175), (17.0, 1047), (18.3, 1319), (19.6, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
