"""Long video 03 (horizontal, about 2:30 with narration): a simple monthly budget that warns you when you overspend.
Budget table, a drop-down so categories always match, SUMIFS for what you spent, over budget in red.
Needs GT_TTS_DIR with kokoro-q8.onnx + voices.npz (see PRODUCTION.md, "Long videos").
Run stills:  python3 tools/long03_budget.py stills/l3 3 9 12 16 24 36 45 53 62 67 78 84 89 96 105
Render:      python3 tools/long03_budget.py outL03   -> outL03.mp4"""
import sys
from gt_long import *

DUR = 111.0
S, SX, SY = 0.72, 80, 236
PX, PW = 1080, 760      # right-hand panel

# Expenses in A2:C9 (Date, Category, Amount). Row 9 starts with a typo ("Grocery") that SUMIFS would miss.
EXP = [("1 Jan", "Rent", 1500), ("3 Jan", "Groceries", 135), ("6 Jan", "Transport", 60),
       ("9 Jan", "Eating out", 75), ("13 Jan", "Groceries", 140), ("18 Jan", "Eating out", 90),
       ("22 Jan", "Transport", 45), ("27 Jan", "Grocery", 150)]
TYPO_ROW = 9                       # sheet row of the typo
CATS = ["Rent", "Groceries", "Transport", "Eating out"]
BUDGET = {"Rent": 1500, "Groceries": 400, "Transport": 120, "Eating out": 150}
C8_NEW = 70                        # step 4 demo: the 22 Jan transport cost changes from 45 to 70


def expenses(fixed=True, c8=45):
    rows = [list(r) for r in EXP]
    if fixed:
        rows[TYPO_ROW - 2][1] = "Groceries"
    rows[6][2] = c8                # sheet row 8
    return rows


def sumifs(rows, cat):             # Excel SUMIFS(C2:C9, B2:B9, cat); text match ignores case
    return sum(n for d, c, n in rows if c.lower() == cat.lower())


def spent(fixed=True, c8=45):
    r = expenses(fixed, c8)
    return {c: sumifs(r, c) for c in CATS}


SP = spent()
LEFT = {c: BUDGET[c] - SP[c] for c in CATS}
SP_TYPO = spent(fixed=False)
SP2 = spent(c8=C8_NEW)
LEFT2 = {c: BUDGET[c] - SP2[c] for c in CATS}
assert SP == {"Rent": 1500, "Groceries": 425, "Transport": 105, "Eating out": 165}
assert LEFT == {"Rent": 0, "Groceries": -25, "Transport": 15, "Eating out": -15}
assert SP_TYPO["Groceries"] == 275          # with the typo, 150 is missed
assert sum(BUDGET.values()) == 2170 and sum(SP.values()) == 2195 and sum(LEFT.values()) == -25
assert LEFT2 == {"Rent": 0, "Groceries": -25, "Transport": -10, "Eating out": -15}
assert sum(SP2.values()) == 2220 and sum(LEFT2.values()) == -50
OVER = [c for c in CATS if LEFT[c] < 0]
OVER2 = [c for c in CATS if LEFT2[c] < 0]
assert OVER == ["Groceries", "Eating out"] and OVER2 == ["Groceries", "Transport", "Eating out"]

W = [150, 230, 170, 40, 230, 160, 150, 140]
LET = "ABCDEFGH"
L, R = "left", "right"
LRED = (1.0, 0.78, 0.81)           # Excel's "Light Red Fill with Dark Red Text"
DKRED = (0.61, 0.0, 0.02)


def money(n):
    return f"{n:,}"


def build_rows(exp_fixed=True, c8=45, bud=0, n_g=0, n_h=0, totals=False, flag_typo=False, exp_alpha=True):
    """bud: how many budget rows (E:F) are filled, n_g / n_h: how many Spent / Left cells, totals: row 6."""
    ex = expenses(exp_fixed, c8)
    sp = spent(exp_fixed, c8)
    hdr = [("Date", INK, L, True), ("Category", INK, L, True), ("Amount", INK, R, True), None]
    hdr += [("Category", INK, L, True), ("Budget", INK, R, True), ("Spent", INK, R, True), ("Left", INK, R, True)] \
        if bud else [None] * 4
    rows = [hdr]
    for i, (d, c, n) in enumerate(ex):
        r = i + 2
        cc = DRED if (flag_typo and r == TYPO_ROW) else INK
        cells = [(d, INK, L, False), (c, cc, L, False), (money(n), INK, R, False), None]
        k = i                      # budget row index (rows 2-5), total row 6
        if k < 4 and k < bud:
            cat = CATS[k]
            cells += [(cat, INK, L, False), (money(BUDGET[cat]), INK, R, False),
                      (money(sp[cat]), GOOD, R, False) if k < n_g else None,
                      (money(BUDGET[cat] - sp[cat]), GOOD, R, False) if k < n_h else None]
        elif k == 4 and totals:
            cells += [("Total", INK, L, True), (money(sum(BUDGET.values())), INK, R, True),
                      (money(sum(sp.values())), INK, R, True),
                      (money(sum(BUDGET[c] - sp[c] for c in CATS)), INK, R, True)]
        else:
            cells += [None] * 4
        rows.append(cells)
    return rows


def draw_sheet(ctx, t, rows, active=None, ants=None, alpha=1.0, red=(), red_a=1.0):
    """red: categories whose Left cell shows Excel's light red fill (drawn under the text)."""
    ctx.save()
    ctx.translate(SX, SY)
    ctx.scale(S, S)
    xs = sheet(ctx, 0, 0, W, rows, active=None, ants=ants, t=t, alpha=alpha, letters=LET)
    for cat in red:
        r = CATS.index(cat) + 2
        ctx.set_source_rgba(*LRED, red_a)
        ctx.rectangle(xs[7] + 1, RH * r + 1, W[7] - 2, RH - 2)
        ctx.fill()
        v = rows[r - 1][7]
        if v:
            text(ctx, v[0], xs[8] - 18, RH * r + 58, 36, DKRED, bold=False, align="right", alpha=red_a)
            text(ctx, v[0], xs[8] - 18, RH * r + 58, 36, GOOD, bold=False, align="right", alpha=1 - red_a)
    if active:
        c0, r0, c1, r1 = active
        ctx.set_source_rgb(*SELB)
        ctx.set_line_width(6)
        ctx.rectangle(xs[c0], RH * r0, xs[c1 + 1] - xs[c0], RH * (r1 - r0 + 1))
        ctx.stroke()
    ctx.restore()
    return xs


def cell_box(xs, c0, r0, c1=None, r1=None):
    c1 = c0 if c1 is None else c1
    r1 = r0 if r1 is None else r1
    return (SX + xs[c0] * S, SY + RH * r0 * S, (xs[c1 + 1] - xs[c0]) * S, RH * (r1 - r0 + 1) * S)


def tint(ctx, box, color, a):
    x, y, w, h = box
    ctx.set_source_rgba(*color, a)
    ctx.rectangle(x, y, w, h)
    ctx.fill()


def outline(ctx, box, color, a=1.0, lw=5):
    x, y, w, h = box
    ctx.set_source_rgba(*color, a)
    ctx.set_line_width(lw)
    ctx.rectangle(x, y, w, h)
    ctx.stroke()


def count(t, start, per, total):
    return int(clamp((t - start) / (per * total)) * total + 0.0001) if t >= start else 0


def issue_list(ctx, t, items):
    for i, (st, s, col) in enumerate(items):
        a = ease((t - st) / 0.35)
        if a <= 0:
            continue
        y = 300 + i * 130
        card(ctx, PX, y - 62, PW, 100, a)
        ctx.set_source_rgba(*col, a)
        rrect(ctx, PX, y - 62, 12, 100, 6)
        ctx.fill()
        text(ctx, s, PX + 44, y + 2, 42, WHITE, align="left", alpha=a)


def summary_card(ctx, x, y, a, left=LEFT):
    card(ctx, x, y, 560, 390, a)
    text(ctx, "Category", x + 40, y + 70, 34, MUTED, align="left", alpha=a)
    text(ctx, "Left", x + 520, y + 70, 34, MUTED, align="right", alpha=a)
    for i, c in enumerate(CATS):
        yy = y + 145 + i * 68
        text(ctx, c, x + 40, yy, 40, WHITE, align="left", alpha=a)
        text(ctx, money(left[c]), x + 520, yy, 40, RED if left[c] < 0 else TEAL, align="right", alpha=a)


def dialog(ctx, x, y, w, h, title_s, a):
    ctx.set_source_rgba(1, 1, 1, a)
    rrect(ctx, x, y, w, h, 16)
    ctx.fill()
    ctx.set_source_rgba(*HEAD, a)
    rrect(ctx, x, y, w, 70, 16)
    ctx.fill()
    ctx.rectangle(x, y + 40, w, 30)
    ctx.fill()
    text(ctx, title_s, x + 30, y + 47, 30, INK, align="left", alpha=a)


def button(ctx, x, y, label, a, pressed=False):
    ctx.set_source_rgba(*(SELB if pressed else (0.88, 0.90, 0.93)), a)
    rrect(ctx, x, y, 150, 60, 10)
    ctx.fill()
    text(ctx, label, x + 75, y + 41, 30, WHITE if pressed else INK, alpha=a)


def field(ctx, x, y, w, s, a, arrow=False, mono=False):
    ctx.set_source_rgba(*GRID, a)
    ctx.set_line_width(2)
    ctx.rectangle(x, y, w, 56)
    ctx.stroke()
    text(ctx, s, x + 16, y + 39, 28, INK, bold=False, align="left", alpha=a, mono=mono)
    if arrow:
        down(ctx, x + w - 28, y + 28, 9, INK, a)


def down(ctx, cx, cy, r, col, a):
    ctx.set_source_rgba(*col, a)
    ctx.move_to(cx - r, cy - r * 0.5)
    ctx.line_to(cx + r, cy - r * 0.5)
    ctx.line_to(cx, cy + r * 0.6)
    ctx.close_path()
    ctx.fill()


def ribbon(ctx, t, start, tab):
    a = ease((t - start) / 0.3)
    ctx.set_source_rgba(1, 1, 1, 0.1 * a)
    rrect(ctx, PX, 236, PW, 80, 14)
    ctx.fill()
    for i, s in enumerate(["Home", "Insert", "Data", "View"]):
        text(ctx, s, PX + 70 + i * 170, 288, 34, TEAL if s == tab else MUTED, align="left", alpha=a)


def pill(ctx, x, y, w, s, a):
    ctx.set_source_rgba(*TEAL, a)
    rrect(ctx, x, y, w, 70, 14)
    ctx.fill()
    text(ctx, s, x + w / 2, y + 47, 32, BG, alpha=a)


def frame(ctx, t):
    # ---- hook 0-7
    if t < 7:
        a = ease(t / 0.5)
        draw_sheet(ctx, t, build_rows(bud=4, n_g=4, n_h=4, totals=True), alpha=0.35 + 0.25 * a, red=OVER)
        text(ctx, "Over budget again?", 1460, 300, 66, WHITE, alpha=a, scale=pop(t / 0.5))
        text(ctx, "Let Excel warn you", 1460, 395, 66, TEAL, alpha=ease((t - 0.6) / 0.4),
             scale=pop((t - 0.6) / 0.5))
        summary_card(ctx, 1180, 470, ease((t - 2.2) / 0.5))
        cap(ctx, t, "A monthly budget that turns red when you overspend", 3.2, 7)
    # ---- the problem 7-18
    elif t < 18:
        head(ctx, t, "", "The problem", 7)
        flag = 11 <= t < 14
        xs = draw_sheet(ctx, t, build_rows(exp_fixed=False, flag_typo=flag))
        if 8 <= t < 11:
            outline(ctx, cell_box(xs, 0, 2, 2, 9), YELLOW, ease((t - 8) / 0.3), 4)
        if flag:
            outline(ctx, cell_box(xs, 1, TYPO_ROW), RED, ease((t - 11) / 0.3), 5)
        issue_list(ctx, t, [(8, "A month of spending", YELLOW), (11, "Grocery or Groceries?", RED),
                            (14, "Which category is over?", TEAL)])
        cap(ctx, t, "Every cost is here, but no totals", 8, 11)
        cap(ctx, t, "One typo and that cost is left out of the total", 11, 14, RED)
        cap(ctx, t, "And you can't see where you overspent", 14, 18, TEAL)
    # ---- step 1: budget table 18-30
    elif t < 30:
        head(ctx, t, "Step 1", "Set your budget", 18)
        bud = 0 if t < 19.5 else max(1, count(t, 20.5, 0.9, 4))
        act = (4, 1, 7, 1) if 19.5 <= t < 20.5 else (4, 2, 5, 5) if 20.5 <= t < 24.5 else None
        xs = draw_sheet(ctx, t, build_rows(exp_fixed=False, bud=bud), active=act)
        a = ease((t - 20.5) / 0.4)
        card(ctx, PX, 250, PW, 150, a)
        text(ctx, "Category", PX + 40, 318, 44, TEAL, align="left", alpha=a)
        text(ctx, "what you spend on", PX + 40, 372, 36, WHITE, bold=False, align="left", alpha=a)
        b = ease((t - 22.0) / 0.4)
        card(ctx, PX, 430, PW, 150, b)
        text(ctx, "Budget", PX + 40, 498, 44, TEAL, align="left", alpha=b)
        text(ctx, "what you plan to spend", PX + 40, 552, 36, WHITE, bold=False, align="left", alpha=b)
        if t >= 25:
            c = ease((t - 25) / 0.4)
            outline(ctx, cell_box(xs, 6, 1, 7, 1), YELLOW, c, 4)
            card(ctx, PX, 610, PW, 170, c, tint=YELLOW, op=0.12)
            text(ctx, "Spent and Left", PX + 40, 680, 40, WHITE, align="left", alpha=c)
            text(ctx, "formulas fill these in", PX + 40, 740, 40, YELLOW, align="left", alpha=c)
        cap(ctx, t, "Add four headings next to your expenses", 19.2, 20.5)
        cap(ctx, t, "List your categories and what you plan to spend", 20.5, 25)
        cap(ctx, t, "Spent and Left will work themselves out", 25, 30, YELLOW)
    # ---- step 2: drop-down list 30-50
    elif t < 50:
        head(ctx, t, "Step 2", "A drop-down for categories", 30)
        fixed = t >= 45.6
        act = (1, 2, 1, 9) if 31 <= t < 42 else (1, 9, 1, 9) if 42 <= t < 47 else None
        xs = draw_sheet(ctx, t, build_rows(exp_fixed=fixed, bud=4, flag_typo=not fixed and t >= 42), active=act)
        if 32.5 <= t < 41.5:
            ribbon(ctx, t, 32.5, "Data")
            pill(ctx, PX, 340, 340, "Data Validation", ease((t - 33.4) / 0.3))
            c = ease((t - 34.4) / 0.3)
            dialog(ctx, PX + 30, 440, 700, 470, "Data Validation", c)
            text(ctx, "Allow:", PX + 70, 560, 30, INK, align="left", alpha=c)
            field(ctx, PX + 70, 580, 300, "List" if t >= 35.6 else "Any value", c, arrow=True)
            text(ctx, "Source:", PX + 70, 700, 30, INK, align="left", alpha=c)
            field(ctx, PX + 70, 720, 420, typed("=$E$2:$E$5", t, 37.0, 1.6), c, mono=True)
            if t >= 37.0:
                outline(ctx, cell_box(xs, 4, 2, 4, 5), BLUE, ease((t - 37.0) / 0.3), 4)
            button(ctx, PX + 540, 820, "OK", c, pressed=t >= 40.2)
        if 42 <= t < 47:
            bx = cell_box(xs, 1, 9)
            x, y, w, h = bx
            ctx.set_source_rgba(0.93, 0.94, 0.96, 1)
            ctx.rectangle(x + w - 34, y + 4, 30, h - 8)
            ctx.fill()
            down(ctx, x + w - 19, y + h / 2, 8, INK, 1)
            if 43 <= t < 45.6:
                a = ease((t - 43) / 0.2)
                ly = y - 4 * 50 - 6 if y + h + 4 * 50 > 960 else y + h
                ctx.set_source_rgba(1, 1, 1, a)
                ctx.rectangle(x, ly, w, 4 * 50 + 6)
                ctx.fill()
                ctx.set_source_rgba(*GRID, a)
                ctx.set_line_width(2)
                ctx.rectangle(x, ly, w, 4 * 50 + 6)
                ctx.stroke()
                for i, cat in enumerate(CATS):
                    if cat == "Groceries" and t >= 44.6:
                        ctx.set_source_rgba(0.75, 0.90, 0.82, a)
                        ctx.rectangle(x + 2, ly + 3 + i * 50, w - 4, 50)
                        ctx.fill()
                    text(ctx, cat, x + 14, ly + 38 + i * 50, 26, INK, bold=False, align="left", alpha=a)
        if t >= 42:
            c = ease((t - 42) / 0.4)
            card(ctx, PX, 280, PW, 150, c)
            text(ctx, "Click a cell in column B", PX + 40, 348, 38, WHITE, align="left", alpha=c)
            text(ctx, "and pick from the list", PX + 40, 400, 38, TEAL, align="left", alpha=c)
        if t >= 46.2:
            c = ease((t - 46.2) / 0.4)
            card(ctx, PX, 460, PW, 150, c, tint=TEAL, op=0.12)
            text(ctx, "Same spelling every time,", PX + 40, 528, 38, WHITE, align="left", alpha=c)
            text(ctx, "so every cost is counted", PX + 40, 580, 38, TEAL, align="left", alpha=c)
        cap(ctx, t, "Select the category cells, B2 to B9", 31, 32.5)
        cap(ctx, t, "Data tab, then Data Validation", 32.5, 35.2)
        cap(ctx, t, "Allow: List. Source: your categories in E2:E5", 35.2, 40)
        cap(ctx, t, "Click OK", 40, 42)
        cap(ctx, t, "Each cell now has a drop-down arrow", 42, 44.6)
        cap(ctx, t, "Fix the typo: pick Groceries", 44.6, 46.2, TEAL)
        cap(ctx, t, "No more typos breaking your totals", 46.2, 50, TEAL)
    # ---- step 3: SUMIFS + Left + totals 50-72
    elif t < 72:
        head(ctx, t, "Step 3", "Spent and Left", 50)
        n_g = 0 if t < 57.6 else 1 if t < 58.2 else count(t, 58.2, 0.25, 4)
        n_h = 0 if t < 62.6 else 1 if t < 63.2 else count(t, 63.2, 0.25, 4)
        tot = t >= 67.2
        act = (6, 2, 6, 2) if 50.8 <= t < 58.2 else (6, 2, 6, 5) if t < 60 else (7, 2, 7, 2) if t < 63.2 \
            else (7, 2, 7, 5) if t < 64.6 else (5, 6, 7, 6) if t < 68.5 else None
        rows = build_rows(bud=4, n_g=n_g, n_h=n_h, totals=tot)
        if 64.6 <= t < 72:
            rows[5][4] = ("Total", INK, L, True)
        xs = draw_sheet(ctx, t, rows, active=act)
        fs, fl = "=SUMIFS($C$2:$C$9,$B$2:$B$9,E2)", "=F2-G2"
        if 50.8 <= t < 60:
            fxbar(ctx, PX, 236, PW, [(typed(fs, t, 51.4, 4.0), INK)])
        elif 60 <= t < 64.6:
            fxbar(ctx, PX, 236, PW, [(typed(fl, t, 60.4, 1.4), INK)])
        a = ease((t - 52.5) / 0.4)
        card(ctx, PX, 340, PW, 150, a)
        text(ctx, "SUMIFS", PX + 40, 408, 44, TEAL, align="left", mono=True, alpha=a)
        text(ctx, "adds the costs for one category", PX + 40, 462, 36, WHITE, bold=False, align="left", alpha=a)
        if 55 <= t < 57.6:
            keys(ctx, t, ["F4"], 55.3, PX + PW / 2, 540)
        b = ease((t - 60.8) / 0.4)
        card(ctx, PX, 520, PW, 150, b)
        text(ctx, "Budget minus Spent", PX + 40, 588, 44, TEAL, align="left", alpha=b)
        text(ctx, "below 0 means overspent", PX + 40, 642, 36, WHITE, bold=False, align="left", alpha=b)
        if 64.6 <= t < 68.5:
            keys(ctx, t, ["Alt", "="], 65.4, PX + PW / 2, 720)
        if t >= 68.5:
            c = ease((t - 68.5) / 0.4)
            outline(ctx, cell_box(xs, 7, 3), RED, c)
            outline(ctx, cell_box(xs, 7, 5), RED, c)
            card(ctx, PX, 700, PW, 150, c, tint=RED, op=0.12)
            text(ctx, "Groceries and Eating out", PX + 40, 765, 38, WHITE, align="left", alpha=c)
            text(ctx, "went over", PX + 40, 820, 38, RED, align="left", alpha=c)
        cap(ctx, t, "In G2, type =SUMIFS(", 50.8, 52.5)
        cap(ctx, t, "Add up column C where column B matches E2", 52.5, 55)
        cap(ctx, t, "Press F4 to lock the ranges with $ signs", 55, 57.6)
        cap(ctx, t, "Fill it down", 57.6, 60)
        cap(ctx, t, "In H2, type =F2-G2 and fill down", 60, 64.6)
        cap(ctx, t, "Select F6 to H6 and press Alt+= for totals", 64.6, 68.5)
        cap(ctx, t, "Two categories are below zero", 68.5, 72, RED)
    # ---- step 4: conditional formatting 72-92
    elif t < 92:
        head(ctx, t, "Step 4", "Over budget in red", 72)
        c8 = C8_NEW if t >= 87.6 else 45
        red = [] if t < 82 else OVER2 if t >= 87.6 else OVER
        act = (7, 2, 7, 5) if 73 <= t < 82 else (2, 8, 2, 8) if 86 <= t < 89 else None
        rows = build_rows(c8=c8, bud=4, n_g=4, n_h=4, totals=True)
        xs = draw_sheet(ctx, t, rows, active=act, red=red,
                        red_a=ease((t - 82) / 0.4) if t < 86 else 1.0)
        if 74.5 <= t < 82:
            ribbon(ctx, t, 74.5, "Home")
            pill(ctx, PX, 340, 440, "Conditional Formatting", ease((t - 75.0) / 0.3))
            m = ease((t - 75.8) / 0.3)
            if t < 77.4:
                ctx.set_source_rgba(1, 1, 1, m)
                rrect(ctx, PX, 430, 480, 230, 12)
                ctx.fill()
                for i, s in enumerate(["Highlight Cells Rules", "Top/Bottom Rules", "Data Bars"]):
                    if i == 0:
                        ctx.set_source_rgba(0.75, 0.90, 0.82, m)
                        ctx.rectangle(PX + 4, 444, 472, 64)
                        ctx.fill()
                    text(ctx, s, PX + 28, 488 + i * 70, 30, INK, bold=i == 0, align="left", alpha=m)
                if t >= 76.6:
                    n = ease((t - 76.6) / 0.25)
                    ctx.set_source_rgba(1, 1, 1, n)
                    rrect(ctx, PX + 490, 430, 270, 230, 12)
                    ctx.fill()
                    for i, s in enumerate(["Greater Than...", "Less Than...", "Between..."]):
                        if i == 1:
                            ctx.set_source_rgba(0.75, 0.90, 0.82, n)
                            ctx.rectangle(PX + 494, 514, 262, 64)
                            ctx.fill()
                        text(ctx, s, PX + 512, 488 + i * 70, 30, INK, bold=i == 1, align="left", alpha=n)
            else:
                c = ease((t - 77.4) / 0.3)
                dialog(ctx, PX, 440, PW, 420, "Less Than", c)
                text(ctx, "Format cells that are LESS THAN:", PX + 40, 560, 28, INK, bold=False, align="left", alpha=c)
                field(ctx, PX + 40, 585, 200, typed("0", t, 78.4, 0.3), c, mono=True)
                text(ctx, "with", PX + 262, 623, 28, INK, bold=False, align="left", alpha=c)
                ctx.set_source_rgba(*LRED, c)
                ctx.rectangle(PX + 40, 670, 560, 56)
                ctx.fill()
                text(ctx, "Light Red Fill with Dark Red Text", PX + 56, 709, 26, DKRED, bold=False, align="left", alpha=c)
                down(ctx, PX + 580, 698, 9, INK, c)
                button(ctx, PX + 570, 770, "OK", c, pressed=t >= 81.2)
        if t >= 82:
            c = ease((t - 82) / 0.4)
            card(ctx, PX, 280, PW, 150, c, tint=RED, op=0.12)
            text(ctx, "Overspent categories", PX + 40, 348, 38, WHITE, align="left", alpha=c)
            text(ctx, "now stand out in red", PX + 40, 400, 38, RED, align="left", alpha=c)
        if t >= 86:
            c = ease((t - 86) / 0.4)
            card(ctx, PX, 460, PW, 190, c)
            text(ctx, "Transport: 45", PX + 40, 530, 38, WHITE, align="left", mono=True, alpha=c)
            text(ctx, "→", PX + 400, 530, 44, WHITE, alpha=c)
            text(ctx, str(C8_NEW), PX + 470, 530, 38, YELLOW, align="left", mono=True, alpha=c)
            if t >= 87.6:
                d = ease((t - 87.6) / 0.3)
                text(ctx, f"Left: {LEFT2['Transport']}, now red", PX + 40, 600, 36, RED, align="left", alpha=d)
        cap(ctx, t, "Select the Left cells, H2 to H5", 73, 74.5)
        cap(ctx, t, "Home tab, Conditional Formatting", 74.5, 76.6)
        cap(ctx, t, "Highlight Cells Rules, then Less Than", 76.6, 78.2)
        cap(ctx, t, "Type 0, keep Light Red Fill, click OK", 78.2, 82)
        cap(ctx, t, "Anything below zero turns red", 82, 86, RED)
        cap(ctx, t, "Change a cost and everything updates", 86, 92, TEAL)
    # ---- recap 92-102
    elif t < 102:
        head(ctx, t, "", "A budget that warns you, in 4 steps", 92)
        items = [(93.0, "1", "List categories and what you plan to spend"),
                 (94.6, "2", "Data Validation drop-down, so names always match"),
                 (96.2, "3", "SUMIFS for Spent, Budget minus Spent for Left"),
                 (97.8, "4", "Conditional Formatting: less than 0 in red")]
        for st, n, s in items:
            a = ease((t - st) / 0.35)
            if a <= 0:
                continue
            y = 300 + (int(n) - 1) * 150
            card(ctx, 80, y - 70, 1760, 120, a)
            tick(ctx, 160, y - 10, 38, a)
            text(ctx, s, 230, y + 4, 46, WHITE, align="left", alpha=a)
        cap(ctx, t, "Works in every current version of Excel", 99, 102, MUTED)
    # ---- outro 102-111
    else:
        a = ease((t - 102) / 0.4)
        text(ctx, "Subscribe", LW / 2, 300, 110, WHITE, alpha=a, scale=pop((t - 102.2) / 0.5))
        text(ctx, "for a new Excel fix every week", LW / 2, 400, 60, TEAL, alpha=ease((t - 102.6) / 0.4))
        text(ctx, "Plus 1 quick Excel trick a day in Shorts", LW / 2, 480, 40, MUTED, bold=False,
             alpha=ease((t - 103.2) / 0.4))
        b = ease((t - 104) / 0.4)
        card(ctx, 460, 580, 1000, 210, b)
        text(ctx, "What do you track in Excel?", LW / 2, 670, 50, WHITE, alpha=b)
        text(ctx, "Tell me in the comments", LW / 2, 745, 44, YELLOW, alpha=b)


# Narration: (visual start, visual end, spoken line, delay in seconds). Windows run back to back.
# Written for the ear: "G two" not "G2", "sum ifs" not "SUMIFS".
NARR = [
    (0, 7, "Over budget again, and not sure where the money went? "
           "Let's build a simple monthly budget that turns red the moment you overspend. Four steps.", 1.6),
    (7, 8, "Here's the problem.", 0.1),
    (8, 11, "You've got a month of spending, but no totals.", 0.1),
    (11, 14, "One cost says grocery instead of groceries. That tiny typo means it gets left out of the total.", 0.1),
    (14, 18, "And you still can't tell which category went over.", 0.1),
    (18, 19.2, "Step one. Set your budget.", 0.2),
    (19.2, 20.5, "Next to your expenses, add four headings. Category, budget, spent, and left.", 0.1),
    (20.5, 25, "List each category once, and how much you plan to spend on it this month.", 0.1),
    (25, 30, "Leave spent and left empty. Formulas will fill those in, in step three.", 0.1),
    (30, 31, "Step two. A drop-down list for categories.", 0.2),
    (31, 32.5, "Select the category cells, B two to B nine.", 0.1),
    (32.5, 35.2, "Go to the Data tab, and click Data Validation.", 0.1),
    (35.2, 40, "Under allow, choose list. For the source, select your categories in E two to E five.", 0.1),
    (40, 42, "Then click OK.", 0.1),
    (42, 44.6, "Now every cell in column B has a drop-down arrow.", 0.1),
    (44.6, 46.2, "So fix the typo by picking groceries from the list.", 0.1),
    (46.2, 50, "The names always match now, so every cost gets counted.", 0.1),
    (50, 50.8, "Step three. Spent and left.", 0.2),
    (50.8, 52.5, "In G two, type equals sum ifs.", 0.1),
    (52.5, 55, "Add up the amounts in column C, where the category in column B matches E two.", 0.1),
    (55, 57.6, "Press F four on each range to add dollar signs, so the ranges stay put.", 0.1),
    (57.6, 60, "Then fill it down.", 0.1),
    (60, 64.6, "In H two, type equals F two minus G two, and fill that down too.", 0.1),
    (64.6, 68.5, "For totals, select F six to H six. On Windows, press Alt and equals for AutoSum.", 0.1),
    (68.5, 72, "Anything below zero is over budget. Here, groceries and eating out.", 0.1),
    (72, 73, "Step four. Make it turn red.", 0.2),
    (73, 74.5, "Select the left cells, H two to H five.", 0.1),
    (74.5, 76.6, "On the Home tab, click Conditional Formatting.", 0.1),
    (76.6, 78.2, "Choose Highlight Cells Rules, then Less Than.", 0.1),
    (78.2, 82, "Type zero, keep light red fill with dark red text, and click OK.", 0.1),
    (82, 86, "Now every category that went over stands out in red.", 0.1),
    (86, 92, "And it keeps working. Change the transport cost from forty five to seventy, "
             "and transport turns red too.", 0.1),
    (92, 93, "So, to build a budget that warns you.", 0.2),
    (93, 94.6, "One. List your categories and budget.", 0.1),
    (94.6, 96.2, "Two. Add a drop-down, so the names always match.", 0.1),
    (96.2, 97.8, "Three. Sum ifs for spent, budget minus spent for left.", 0.1),
    (97.8, 99, "Four. Conditional formatting turns anything below zero red.", 0.1),
    (99, 102, "This works in every current version of Excel.", 0.1),
    (102, 111, "If this helped, subscribe for a new Excel fix every week. "
               "And tell me in the comments. What do you track in Excel?", 0.4),
]
assert all(a[1] == b[0] for a, b in zip(NARR, NARR[1:])) and NARR[-1][1] == DUR

SFX = dict(clicks=[19.5, 31.0, 33.4, 35.6, 40.2, 43.0, 44.6, 50.8, 55.3, 57.6, 58.2, 62.6, 63.2, 65.4,
                   73.0, 75.0, 76.6, 81.2, 86.0],
           whooshes=[0.0, 7.0, 18.0, 30.0, 42.0, 50.0, 72.0, 82.0, 92.0, 102.0],
           pops=[8.0, 11.0, 14.0, 20.5, 25.0, 46.2, 68.5, 82.0, 87.6, 102.2],
           dings=[(45.6, 1175), (57.8, 1319), (62.8, 1175), (67.4, 1047), (82.2, 1319), (87.8, 1175),
                  (93.0, 1047), (94.6, 1175), (96.2, 1319), (97.8, 1568)])


if __name__ == "__main__":
    out = sys.argv[1]
    cache = os.path.join(os.path.dirname(os.path.abspath(out)), "tts_cache")
    voices = tts_lines([n[2] for n in NARR], cache, voice=os.environ.get("GT_VOICE", "af_heart"))
    tl = Timeline(NARR, voices)
    real_frame = lambda ctx, t: frame(ctx, tl.visual(t))
    print(f"length with narration: {tl.dur:.1f}s")
    if len(sys.argv) > 2:
        # stills are given in visual seconds so they line up with the scene times above
        render_long(lambda ctx, t: frame(ctx, t), DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render_long(real_frame, tl.dur, out + "_v.mp4")
        sfx = sfx_track(tl.dur, clicks=[tl.real(x) for x in SFX["clicks"]],
                        whooshes=[tl.real(x) for x in SFX["whooshes"]], pops=[tl.real(x) for x in SFX["pops"]],
                        dings=[(tl.real(x), f) for x, f in SFX["dings"]])
        vo, env = tl.voice_track()
        bed, lead = theme_stems(tl.dur)
        mix_long(out + ".wav", tl.dur, vo, env, bed, lead, sfx)
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
