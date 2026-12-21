import sys
from gt_engine import *
from gt_sheet import *

DUR = 25.5
X0, Y0 = 60, 650
CW = [230, 160, 60, 270, 180]              # A City, B Sales, C gap, D City, E Sales
OLD = [("Darwin", 420), ("Perth", 610), ("Cairns", 380), ("Hobart", 290), ("Sydney", 540)]
NEW = [(c, 700 if c == "Cairns" else s) for c, s in OLD]


def sortby(d, order=-1):
    return sorted(d, key=lambda r: r[1] * (1 if order == 1 else -1))


assert [c for c, _ in sortby(OLD)] == ["Perth", "Sydney", "Darwin", "Cairns", "Hobart"]
assert [c for c, _ in sortby(NEW)] == ["Cairns", "Perth", "Sydney", "Darwin", "Hobart"]
R, L = "right", "left"
T_CHG = 13.6


def draw(ctx, t, data, out=None, hot=None, outhot=None, active=None, alpha=1.0, shown=5, heads=True):
    h = [("City", INK, L, True), ("Sales", INK, R, True), None]
    h += [("Top cities", INK, L, True), ("Sales", INK, R, True)] if heads else [None, None]
    rows = [h]
    for i in range(5):
        c, s = data[i]
        col = BLUE if c == hot else INK
        row = [(c, col, L, c == hot), (str(s), col, R, c == hot), None]
        if out and i < shown:
            c2, s2 = out[i]
            k = BLUE if c2 == outhot else GOOD
            row += [(c2, k, L, True), (str(s2), k, R, True)]
        else:
            row += [None, None]
        rows.append(row)
    sheet(ctx, X0, Y0, CW, rows, active=active, alpha=alpha)


def frame(ctx, t):
    if t < 3.0:
        title(ctx, t, "A list that", "SORTS ITSELF", YELLOW, 0.0)
        ch = t >= 1.3
        draw(ctx, t, NEW if ch else OLD, sortby(NEW if ch else OLD), hot="Cairns" if ch else None,
             outhot="Cairns" if ch else None, alpha=0.45 + 0.55 * ease(t / 0.5))
        caption(ctx, t, "Change a number, it re-sorts", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still sorting", "BY HAND?", RED, 3.0)
        s = sortby(OLD)
        ch = t >= 5.3
        if ch:
            s = [(c, 700 if c == "Cairns" else v) for c, v in s]
        rows = [[("City", INK, L, True), ("Sales", INK, R, True)]]
        for c, v in s:
            col = DRED if ch and c == "Cairns" else INK
            rows.append([(c, col, L, col is DRED), (str(v), col, R, col is DRED)])
        sheet(ctx, 210, Y0, [340, 260], rows, active=(1, 5, 1, 5) if t >= 4.8 else None)
        caption(ctx, t, "You sort it once...", 3.4, 5.3, WHITE)
        caption(ctx, t, "One change. Wrong order again", 5.3, 8.0, RED)
    elif t < 16.5:
        title(ctx, t, "One formula:", "SORTBY", TEAL, 8.0)
        f = "=SORTBY(A2:B6,B2:B6,-1)"
        fx_bar(ctx, X0, Y0, RN + sum(CW), [(typed(f, t, 8.4, 2.2), INK)])
        ch = t >= T_CHG
        d = NEW if ch else OLD
        spill = t >= 11.0
        n = int(clamp((t - 11.0) / 0.5) * 5 + 1e-6)
        draw(ctx, t, d, sortby(d) if spill else None, hot="Cairns" if ch else None, outhot="Cairns" if ch else None,
             shown=n, active=(3, 2, 4, 6) if spill else (3, 2, 3, 2))
        if 10.6 <= t < 11.6:
            keycaps(ctx, t, ["Enter"], 10.4, y=1410)
        caption(ctx, t, "What to show, what to sort by", 8.9, 11.0, WHITE)
        caption(ctx, t, "-1 means biggest first", 11.4, 13.4, YELLOW)
        caption(ctx, t, "Cairns jumps to 700... and to the top", T_CHG, 16.5, TEAL)
    elif t < 21.5:
        title(ctx, t, "Why it's", "BETTER", TEAL, 16.5)
        draw(ctx, t, NEW, sortby(NEW))
        benefits(ctx, t, [(17.0, "Re-sorts by itself"), (18.3, "Your own list stays put"),
                          (19.6, "Use 1 for smallest first")], 16.5)
    else:
        outro(ctx, t, 21.5, "Works in Excel 2021, 2024", "and Microsoft 365")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[8.4 + 0.1 * i for i in range(23)] + [5.2, 10.85, 13.5],
                   whooshes=[0.0, 1.3, 3.0, 8.0, 11.0, 13.6, 16.5, 21.5],
                   pops=[5.3, 11.0, 21.7],
                   dings=[(13.8, 1319), (17.0, 1047), (18.3, 1319), (19.6, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
