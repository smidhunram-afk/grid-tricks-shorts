import sys
from gt_engine import *
from gt_sheet import *

DUR = 25.5
Y0 = 650
DATA = [("Pens", 12, 2.50), ("Paper", 8, 6.25), ("Folders", 15, 3.20), ("Labels", 20, 1.75), ("Staples", 5, 4.40)]
TOT = [f"{q * p:.2f}" for _, q, p in DATA]
assert TOT == ["30.00", "50.00", "48.00", "35.00", "22.00"]
SW, SX = [260, 170, 200, 230], 80          # source sheet: A Item, B Qty, C Price, D Total (=B*C)
DW, DX = [380, 300], 170                   # Summary sheet: A Total (pasted), B Paid
PAID = ["Yes", "No", "Yes", "Yes", "No"]
R, L = "right", "left"


def tab(ctx, x, s):
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, x, Y0 + RH * 7 + 16, 250, 62, 10)
    ctx.fill()
    text(ctx, s, x + 125, Y0 + RH * 7 + 58, 34, SELB)


def source(ctx, t, ants=False):
    rows = [[("Item", INK, L, True), ("Qty", INK, R, True), ("Price", INK, R, True), ("Total", INK, R, True)]]
    for (n, q, p), v in zip(DATA, TOT):
        rows.append([(n, INK, L, False), (str(q), INK, R, False), (f"{p:.2f}", INK, R, False), (v, INK, R, True)])
    fx_bar(ctx, SX, Y0, RN + sum(SW), [("=B2*C2", INK)])
    sheet(ctx, SX, Y0, SW, rows, active=None if ants else (3, 2, 3, 6), ants=(3, 2, 3, 6) if ants else None, t=t)
    tab(ctx, SX, "Orders")


def dest(ctx, vals, fx, alpha=1.0):
    """vals(i) -> (text, colour) or None for A2:A6."""
    rows = [[("Total", INK, R, True), ("Paid", INK, L, True)]]
    for i in range(5):
        v = vals(i)
        rows.append([(v[0], v[1], R, True) if v else None, (PAID[i], INK, L, False)])
    if fx is not None:
        fx_bar(ctx, DX, Y0, RN + sum(DW), fx)
    sheet(ctx, DX, Y0, DW, rows, active=(0, 2, 0, 6), alpha=alpha)
    tab(ctx, DX, "Summary")


def bad(i):
    return ("#REF!", DRED)


def dialog(ctx, t, start, end, pick_at):
    a = ease((t - start) / 0.25) * (1 - ease((t - end) / 0.2))
    if a <= 0:
        return
    x, y, w, h = 300, 760, 560, 500
    ctx.set_source_rgba(0, 0, 0, 0.35 * a)
    rrect(ctx, x + 10, y + 14, w, h, 18)
    ctx.fill()
    ctx.set_source_rgba(0.97, 0.98, 0.99, a)
    rrect(ctx, x, y, w, h, 18)
    ctx.fill()
    text(ctx, "Paste Special", x + 34, y + 62, 38, INK, align="left", alpha=a)
    sel = "Values" if t >= pick_at else "All"
    for i, s in enumerate(["All", "Formulas", "Values", "Formats"]):
        yy = y + 138 + i * 70
        ctx.set_source_rgba(*INK, a)
        ctx.set_line_width(4)
        ctx.new_sub_path()
        ctx.arc(x + 60, yy - 12, 18, 0, 2 * math.pi)
        ctx.stroke()
        if s == sel:
            ctx.set_source_rgba(*SELB, a)
            ctx.arc(x + 60, yy - 12, 10, 0, 2 * math.pi)
            ctx.fill()
        text(ctx, s, x + 100, yy, 36, GOOD if s == sel == "Values" else INK, bold=s == sel, align="left", alpha=a)
    ctx.set_source_rgba(*SELB, a)
    rrect(ctx, x + w - 170, y + h - 88, 136, 60, 10)
    ctx.fill()
    text(ctx, "OK", x + w - 102, y + h - 46, 32, WHITE, alpha=a)


def good(t, start):
    return lambda i: (TOT[i], GOOD) if t >= start + 0.08 * i else bad(i)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "Pasted a formula?", "FIX #REF!", YELLOW, 0.0)
        dest(ctx, good(t, 1.3), None, alpha=0.45 + 0.55 * ease(t / 0.5))
        caption(ctx, t, "Paste the values instead", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Copy, paste and...", "IT BREAKS", RED, 3.0)
        if t < 5.4:
            source(ctx, t, ants=t >= 4.1)
            keycaps(ctx, t, ["Ctrl", "C"], 3.6, y=1410)
            caption(ctx, t, "Copy the totals", 3.4, 5.4, WHITE)
        else:
            on = t >= 6.2
            dest(ctx, bad if on else (lambda i: None), [("=#REF!*#REF!", DRED)] if on else [])
            keycaps(ctx, t, ["Ctrl", "V"], 5.6, y=1410)
            caption(ctx, t, "The formula came along too", 6.2, 8.0, RED)
    elif t < 16.3:
        title(ctx, t, "Copy, then press", "CTRL+ALT+V", TEAL, 8.0)
        on = t >= 13.0
        dest(ctx, (lambda i: (TOT[i], GOOD) if t >= 13.0 + 0.1 * i else None) if on else (lambda i: None),
             [(TOT[0].rstrip("0").rstrip("."), INK)] if on else [])
        dialog(ctx, t, 9.7, 12.8, 11.4)
        if t < 10.6:
            keycaps(ctx, t, ["Ctrl", "Alt", "V"], 8.8, y=1410)
        elif t < 13.0:
            for k, s in ((["V"], 10.9), (["Enter"], 12.1)):
                if s <= t < (12.1 if k == ["V"] else 13.0):
                    keycaps(ctx, t, k, s, y=1410)
        caption(ctx, t, "Paste Special opens", 9.7, 10.9, WHITE)
        caption(ctx, t, "Press V for Values, then Enter", 10.9, 13.0, YELLOW)
        caption(ctx, t, "Just the numbers. No formula", 13.2, 16.3, TEAL)
    elif t < 21.5:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.3)
        dest(ctx, good(99, 0), None)
        benefits(ctx, t, [(16.9, "No broken formulas"), (18.2, "Keeps the new sheet's style"),
                          (19.5, "Excel 365: Ctrl+Shift+V")], 16.3)
    else:
        outro(ctx, t, 21.5, "Works in Excel 2007 and later", "on Windows")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[3.95, 4.0, 5.95, 6.0, 9.15, 9.2, 9.25, 11.3, 12.5],
                   whooshes=[0.0, 1.3, 3.0, 5.4, 8.0, 13.0, 16.3, 21.5],
                   pops=[6.2, 9.7, 11.4, 21.7],
                   dings=[(13.1, 1319), (16.9, 1047), (18.2, 1319), (19.5, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
