import sys
from gt_engine import *

DUR = 25.0
X0, Y0, RH = 90, 650, 66
COLW = [60, 240, 250, 350]  # row#, A Name, B Status, D-style result panel drawn separately
ROWS = [("Ava", "Done"), ("Ben", "Open"), ("Ava", "Open"), ("Chloe", "Done"), ("Ava", "Done"),
        ("Ben", "Done"), ("Chloe", "Open"), ("Ava", "Done"), ("Ben", "Open")]
LAST = 1 + len(ROWS)
WHO, WHAT = "Ava", "Done"
M1 = [i for i, r in enumerate(ROWS) if r[0] == WHO]
M2 = [i for i, r in enumerate(ROWS) if r[1] == WHAT]
BOTH = [i for i in M1 if i in M2]
ANS = len(BOTH)
P1 = f'A2:A{LAST},"{WHO}"'
P2 = f'B2:B{LAST},"{WHAT}"'
GOOD = (0.05, 0.45, 0.25)
LGREEN = (0.78, 0.94, 0.82)
LBLUE = (0.80, 0.88, 1.0)
LYEL = (1.0, 0.93, 0.68)
C1, C2 = (0.15, 0.38, 0.85), (0.72, 0.45, 0.0)
SW = sum(COLW[:3])
PX = X0 + SW + 30                # result panel x
PW = W - 90 - PX
COUNT_T = 13.0


def cx(i):
    return X0 + sum(COLW[:i])


def rowy(r):
    return Y0 + RH * r


def fx_bar(ctx, segs):
    fy = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fy, W - 180, 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 20, fy + 47, 28, MUTED, align="left")
    x = X0 + 70
    for s, col in segs:
        x += text(ctx, s, x, fy + 47, 30, col, align="left", mono=True)


def sheet(ctx, t, m1=0.0, m2=0.0, both=None, scan=None, alpha=1.0):
    """m1/m2 tint the cells that match each condition; both = time matching rows go green."""
    ctx.push_group()
    h = RH * (LAST + 1)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, SW, h, 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, SW, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], h)
    ctx.fill()
    for i, L in enumerate("AB"):
        text(ctx, L, cx(i + 1) + COLW[i + 1] / 2, Y0 + 44, 28, MUTED)
    for idx, c, col, a in ((M1, 1, LBLUE, m1), (M2, 2, LYEL, m2)):
        if a > 0:
            ctx.set_source_rgba(*col, a)
            for i in idx:
                ctx.rectangle(cx(c), rowy(i + 2), COLW[c], RH)
            ctx.fill()
    n = 0
    if both is not None:
        for j, i in enumerate(BOTH):
            k = clamp((t - both - 0.35 * j) / 0.25)
            if k > 0:
                n += 1
                ctx.set_source_rgba(*LGREEN, k)
                ctx.rectangle(cx(1), rowy(i + 2), COLW[1] + COLW[2], RH)
                ctx.fill()
    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, LAST + 1):
        ctx.move_to(X0, rowy(r))
        ctx.line_to(X0 + SW, rowy(r))
    for c in (1, 2):
        ctx.move_to(cx(c), Y0)
        ctx.line_to(cx(c), Y0 + h)
    ctx.stroke()
    for r in range(1, LAST + 1):
        text(ctx, str(r), X0 + COLW[0] / 2, rowy(r) + 44, 26, MUTED)
    text(ctx, "Name", cx(1) + 20, rowy(1) + 44, 30, INK, align="left")
    text(ctx, "Status", cx(2) + 20, rowy(1) + 44, 30, INK, align="left")
    for i, (a, b) in enumerate(ROWS):
        hit = both is not None and i in BOTH[:n]
        for c, s in ((1, a), (2, b)):
            text(ctx, s, cx(c) + 20, rowy(i + 2) + 44, 30, GOOD if hit else INK, bold=hit, align="left")
    if scan is not None:
        ctx.set_source_rgb(*RED)
        ctx.set_line_width(5)
        ctx.rectangle(cx(1), rowy(scan + 2), COLW[1] + COLW[2], RH)
        ctx.stroke()
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)
    return n


def panel(ctx, label, big, col, s=1.0, alpha=1.0):
    y, h = Y0 + 150, 350
    ctx.set_source_rgba(1, 1, 1, 0.10 * alpha)
    rrect(ctx, PX, y, PW, h, 24)
    ctx.fill()
    text(ctx, label, PX + PW / 2, y + 70, 36, WHITE, alpha=alpha)
    text(ctx, big, PX + PW / 2, y + 255, 170, col, alpha=alpha, scale=s)


def frame(ctx, t):
    lab = f"{WHO} + {WHAT}"
    if t < 3.0:
        title(ctx, t, "Count with", "2 CONDITIONS", YELLOW, 0.0)
        a = 0.45 + 0.55 * ease(t / 0.5)
        n = sheet(ctx, t, both=0.9, alpha=a)
        panel(ctx, lab, str(n) if n else "?", TEAL if n else YELLOW, alpha=a)
        caption(ctx, t, "One formula does it", 1.0, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "Still counting", "BY EYE?", RED, 3.0)
        scan = int(clamp((t - 3.5) / 3.6, 0, 0.999) * len(ROWS))
        sheet(ctx, t, scan=scan)
        panel(ctx, lab, "?", RED)
        caption(ctx, t, f"How many has {WHO} done?", 3.4, 5.8, WHITE)
        caption(ctx, t, "Easy to miss one", 5.8, 8.0, RED)
    elif t < 15.5:
        title(ctx, t, "Let Excel count", "COUNTIFS", TEAL, 8.0)
        def ty(s, st, d):
            return s[:int(clamp((t - st) / d) * len(s))]
        fx_bar(ctx, [(ty("=COUNTIFS(", 8.5, 0.7), INK), (ty(P1, 9.3, 1.1), C1), (ty(",", 10.9, 0.05), INK),
                     (ty(P2, 11.0, 1.1), C2), (ty(")", 12.5, 0.05), INK)])
        n = sheet(ctx, t, m1=clamp((t - 10.4) / 0.3), m2=clamp((t - 12.1) / 0.3), both=COUNT_T)
        k = clamp((t - COUNT_T - 0.35 * (n - 1)) / 0.3) if n else 1
        panel(ctx, lab, str(n) if n else "", TEAL, s=pop(k) if k < 1 else 1)
        caption(ctx, t, "Where to look, what to find", 8.6, 10.9, WHITE)
        caption(ctx, t, "Then the second condition", 10.9, 12.9, WHITE)
        caption(ctx, t, "Counts only if both match", 12.9, 15.5, TEAL)
    elif t < 21.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 15.5)
        sheet(ctx, t, both=0.0)
        benefits(ctx, t, [(16.1, "Updates by itself"), (17.5, "Add more conditions"),
                          (18.9, "No filtering first")], 15.5)
    else:
        outro(ctx, t, 21.0, "Works in Excel 2007 and later", "and Google Sheets")


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        make_audio(out + ".wav", DUR,
                   clicks=[3.5 + 0.4 * i for i in range(len(ROWS))] + [8.5 + 0.07 * i for i in range(10)]
                   + [9.3 + 0.1 * i for i in range(11)] + [11.0 + 0.1 * i for i in range(11)],
                   whooshes=[0.0, 3.0, 8.0, 15.5, 21.0],
                   pops=[3.4, 5.8, 10.4, 12.1, 21.2],
                   dings=[(COUNT_T + 0.35 * j, 1047 * 2 ** (j * 4 / 12)) for j in range(ANS)]
                   + [(16.1, 1047), (17.5, 1319), (18.9, 1568)])
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
