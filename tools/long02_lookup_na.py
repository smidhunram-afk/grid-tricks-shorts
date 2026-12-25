"""Long video 02 (horizontal, about 2:45 with narration): VLOOKUP / XLOOKUP showing #N/A? 4 causes and fixes.
Needs GT_TTS_DIR with kokoro-q8.onnx + voices.npz (see PRODUCTION.md, "Long videos").
Run stills:  python3 tools/long02_lookup_na.py stills/l2 3 14 22 28 40 50 59 66 71 80 89 94 97 104 112
Render:      python3 tools/long02_lookup_na.py outL02   -> outL02.mp4"""
import sys
from gt_long import *

DUR = 117.0
S, SX, SY = 0.8, 80, 236
PX, PW = 920, 920        # right-hand panel
FX_Y = 860               # full-width formula bar under the sheet
L, R = "left", "right"
AMBER = (0.62, 0.42, 0.02)

# ---- main example: orders on the left, a price list on the right
PRICES = [("A-101", 4.50), ("A-102", 6.00), ("B-205", 12.00), ("C-310", 3.25), ("C-311", 8.75)]
ORDERS = ["A-101", "B-205 ", "C-310", "D-400", "A-102"]      # "B-205 " has a trailing space


def trim(s):             # Excel TRIM: no leading/trailing spaces, inner runs squeezed to one
    return " ".join(w for w in s.split(" ") if w)


def vlookup(key, table):  # exact match (4th argument FALSE); None = #N/A
    for k, v in table:
        if type(k) is type(key) and (k.lower() == key.lower() if isinstance(k, str) else k == key):
            return v
    return None


RAW = [vlookup(k, PRICES) for k in ORDERS]
TRIMMED = [vlookup(trim(k), PRICES) for k in ORDERS]
FINAL = [v if v is not None else "Not in list" for v in TRIMMED]
assert RAW == [4.50, None, 3.25, None, 6.00]
assert TRIMMED == [4.50, 12.00, 3.25, None, 6.00]
assert len(ORDERS[1]) == 6 and len(trim(ORDERS[1])) == 5
assert FINAL[3] == "Not in list" and "D-400" not in [k for k, _ in PRICES]
LASTP = len(PRICES) + 1  # price list ends in row 6
assert LASTP == 6

F_RAW = "=VLOOKUP(A2,$D$2:$E$6,2,FALSE)"
F_APPROX = "=VLOOKUP(A2,$D$2:$E$6,2)"
F_TRIM = "=VLOOKUP(TRIM(A2),$D$2:$E$6,2,FALSE)"
F_IFERR = '=IFERROR(VLOOKUP(TRIM(A2),$D$2:$E$6,2,FALSE),"Not in list")'
F_XL = '=XLOOKUP(TRIM(A2),$D$2:$D$6,$E$2:$E$6,"Not in list")'

# ---- cause 3 example: staff IDs, one typed in as text
STAFF = [(1041, "Maya"), (1042, "Tom"), (1043, "Lena"), (1044, "Omar")]
IDS_BEFORE = [1042, "1044", 1041]
IDS_AFTER = [1042, 1044, 1041]
S_BEFORE = [vlookup(k, STAFF) for k in IDS_BEFORE]
S_AFTER = [vlookup(k, STAFF) for k in IDS_AFTER]
assert S_BEFORE == ["Tom", None, "Maya"] and S_AFTER == ["Tom", "Omar", "Maya"]

W = [210, 240, 60, 210, 190]


def money(v):
    return f"{v:.2f}"


def hdr(a="Code", b="Price"):
    return [(a, INK, L, True), (b, INK, R if b == "Price" else L, True), None, (a, INK, L, True),
            (b, INK, R if b == "Price" else L, True)]


def main_rows(results=None, typing_b2=False):
    """results: list per order (number, None for #N/A, or text), or None = column B empty."""
    rows = [hdr()]
    for i in range(5):
        k = ORDERS[i]
        shown = k.replace(" ", "·")
        cells = [(shown, INK, L, False)]
        if results is None or (typing_b2 and i == 0):
            cells.append(None)
        else:
            v = results[i]
            if v is None:
                cells.append(("#N/A", DRED, L, True))
            elif isinstance(v, str):
                cells.append((v, AMBER, L, True))
            else:
                cells.append((money(v), INK, R, False))
        cells.append(None)
        cells += [(PRICES[i][0], INK, L, False), (money(PRICES[i][1]), INK, R, False)]
        rows.append(cells)
    return rows


def staff_rows(after=False):
    ids = IDS_AFTER if after else IDS_BEFORE
    res = S_AFTER if after else S_BEFORE
    rows = [hdr("ID", "Name")]
    for i in range(4):
        cells = [None, None, None]
        if i < 3:
            k = ids[i]
            cells[0] = (str(k), INK, L if isinstance(k, str) else R, False)
            cells[1] = ("#N/A", DRED, L, True) if res[i] is None else (res[i], INK, L, False)
        cells += [(str(STAFF[i][0]), INK, R, False), (STAFF[i][1], INK, L, False)]
        rows.append(cells)
    return rows


def draw_sheet(ctx, t, rows, active=None, alpha=1.0):
    ctx.save()
    ctx.translate(SX, SY)
    ctx.scale(S, S)
    xs = sheet(ctx, 0, 0, W, rows, active=active, t=t, alpha=alpha, letters="ABCDE")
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


def green_corner(ctx, box, a=1.0):
    x, y, w, h = box
    ctx.set_source_rgba(0.10, 0.55, 0.20, a)
    ctx.move_to(x + 2, y + 2)
    ctx.line_to(x + 18, y + 2)
    ctx.line_to(x + 2, y + 18)
    ctx.close_path()
    ctx.fill()


def warn_icon(ctx, x, y, a=1.0):
    ctx.set_source_rgba(1, 1, 1, a)
    rrect(ctx, x, y, 52, 52, 8)
    ctx.fill()
    ctx.set_source_rgba(0.95, 0.70, 0.10, a)
    ctx.move_to(x + 26, y + 8)
    ctx.line_to(x + 46, y + 42)
    ctx.line_to(x + 6, y + 42)
    ctx.close_path()
    ctx.fill()
    text(ctx, "!", x + 26, y + 40, 26, INK, alpha=a)


def panel_card(ctx, y, h, lines, a, tint_c=(1, 1, 1), op=0.07):
    """lines: [(text, colour, size, mono)] stacked inside one card."""
    if a <= 0:
        return
    card(ctx, PX, y, PW, h, a, tint=tint_c, op=op)
    yy = y + 20
    for s, col, size, mono in lines:
        yy += size * 1.45
        text(ctx, s, PX + 40, yy - size * 0.35, size, col, bold=not (size < 36 and not mono), align="left",
             mono=mono, alpha=a)


def fill_b(t, start, before, after, per=0.18):
    n = int(clamp((t - start) / (per * 5)) * 5 + 0.0001) if t >= start else 0
    return [after[i] if i < n else before[i] for i in range(5)]


def frame(ctx, t):
    # ---- hook 0-8
    if t < 8:
        a = ease(t / 0.5)
        draw_sheet(ctx, t, main_rows(RAW), alpha=0.35 + 0.25 * a)
        text(ctx, "#N/A in your lookup?", 1350, 360, 76, WHITE, alpha=a, scale=pop(t / 0.5))
        text(ctx, "4 causes, 4 fixes", 1350, 470, 70, TEAL, alpha=ease((t - 0.8) / 0.4), scale=pop((t - 0.8) / 0.5))
        b = ease((t - 2.2) / 0.5)
        for i, s in enumerate(["Approximate match", "Extra spaces", "Numbers stored as text", "Really missing"]):
            text(ctx, f"{i + 1}  {s}", 1000, 590 + i * 62, 38, MUTED, bold=False, align="left", alpha=b)
        cap(ctx, t, "Works for VLOOKUP and XLOOKUP", 3.2, 8)
    # ---- the problem 8-18
    elif t < 18:
        head(ctx, t, "", "The problem", 8)
        xs = draw_sheet(ctx, t, main_rows(RAW))
        fxbar(ctx, 80, FX_Y, 1760, [(F_RAW, INK)], ease((t - 8.3) / 0.3))
        if t >= 9.5:
            for i, v in enumerate(RAW):
                if v is None:
                    tint(ctx, cell_box(xs, 1, i + 2), RED, 0.25 * ease((t - 9.5) / 0.3))
        items = [(11.5, "1", "Approximate match"), (13, "2", "Extra spaces"),
                 (14.5, "3", "Numbers stored as text"), (16, "4", "The value really isn't there")]
        for st, n, s in items:
            a = ease((t - st) / 0.35)
            if a <= 0:
                continue
            y = 250 + (int(n) - 1) * 130
            card(ctx, PX, y, PW, 104, a)
            text(ctx, n, PX + 50, y + 68, 44, TEAL, alpha=a)
            text(ctx, s, PX + 100, y + 67, 42, WHITE, align="left", alpha=a)
        cap(ctx, t, "Orders on the left, prices on the right", 8.5, 9.5)
        cap(ctx, t, "Two lookups say #N/A", 9.5, 11, RED)
        cap(ctx, t, "It's almost always one of these four", 11, 18, TEAL)
    # ---- cause 1: exact match 18-36
    elif t < 36:
        head(ctx, t, "Cause 1", "Approximate match", 18)
        draw_sheet(ctx, t, main_rows(RAW), active=(1, 2, 1, 2))
        hl = t >= 20.5
        fxbar(ctx, 80, FX_Y, 1760, [("=VLOOKUP(A2,$D$2:$E$6,2", INK), (",FALSE", SELB if hl else INK), (")", INK)])
        if hl:
            c = ease((t - 20.5) / 0.3)
            font(ctx, 32, mono=True)
            x0 = 80 + 70 + TE(ctx, "=VLOOKUP(A2,$D$2:$E$6,2").x_advance
            w = TE(ctx, ",FALSE").x_advance
            outline(ctx, (x0 - 1, FX_Y + 6, w + 8, 52), SELB, c, 4)
        panel_card(ctx, 236, 170, [("...,2,FALSE)", TEAL, 44, True), ("FALSE or 0 = exact match", WHITE, 34, False)],
                   ease((t - 20.8) / 0.4), TEAL, 0.12)
        panel_card(ctx, 430, 170, [(F_APPROX, RED, 40, True), ("No 4th part = approximate match", WHITE, 34, False)],
                   ease((t - 24.2) / 0.4), RED, 0.10)
        if t >= 26.5:
            c = ease((t - 26.5) / 0.4)
            text(ctx, "Needs a sorted list, or you get", PX + 40, 668, 34, MUTED, bold=False, align="left", alpha=c)
            text(ctx, "#N/A or the wrong price", PX + 40, 716, 34, YELLOW, align="left", alpha=c)
        if t >= 32:
            c = ease((t - 32) / 0.4)
            ctx.set_source_rgba(*BG, c)
            ctx.rectangle(PX, 420, PW, 360)
            ctx.fill()
            panel_card(ctx, 430, 170, [("XLOOKUP", TEAL, 44, True), ("does an exact match by default", WHITE, 34, False)],
                       c)
        cap(ctx, t, "Check the end of the formula", 19.5, 22)
        cap(ctx, t, "FALSE (or 0) means exact match", 22, 24, TEAL)
        cap(ctx, t, "Leave it off and VLOOKUP looks for a near match", 24, 30, YELLOW)
        cap(ctx, t, "Ours ends in FALSE, so this isn't the problem here", 30, 32)
        cap(ctx, t, "XLOOKUP is exact unless you tell it otherwise", 32, 36, TEAL)
    # ---- cause 2: extra spaces 36-56
    elif t < 56:
        head(ctx, t, "Cause 2", "Extra spaces", 36)
        res = fill_b(t, 48, RAW, TRIMMED) if t >= 48 else RAW
        typing = 42.5 <= t < 48
        act = None if t < 42.5 else (1, 2, 1, 2) if t < 48 else (1, 2, 1, 6) if t < 50 else None
        xs = draw_sheet(ctx, t, main_rows(res, typing_b2=typing), active=act)
        if t < 42.5:
            fxbar(ctx, 80, FX_Y, 1760, [(typed("=LEN(A3)", t, 38.0, 1.2), INK)])
            outline(ctx, cell_box(xs, 0, 3), RED, ease((t - 38) / 0.3), 5)
            a = ease((t - 39.4) / 0.4)
            panel_card(ctx, 236, 170, [("=LEN(A3)  →  6", TEAL, 44, True),
                                       ("but B-205 has 5 characters", WHITE, 34, False)], a)
            b = ease((t - 40.6) / 0.4)
            panel_card(ctx, 430, 150, [("B-205·", RED, 50, True)], b, RED, 0.10)
            if b > 0:
                text(ctx, "· = a space you can't see", PX + 40, 560, 32, MUTED, bold=False, align="left", alpha=b)
        else:
            fxbar(ctx, 80, FX_Y, 1760, [(typed(F_TRIM, t, 43.0, 3.6), INK)] if t < 48 else
                  [("=VLOOKUP(", INK), ("TRIM(A2)", TEAL if t >= 48 else INK), (",$D$2:$E$6,2,FALSE)", INK)])
            a = ease((t - 43.5) / 0.4)
            panel_card(ctx, 236, 170, [("TRIM(A2)", TEAL, 44, True), ("removes the spaces before the lookup", WHITE, 34, False)], a)
        if t >= 49:
            c = ease((t - 49) / 0.3)
            outline(ctx, cell_box(xs, 1, 3), TEAL, c, 5)
            panel_card(ctx, 430, 150, [("B-205 found:  12.00", TEAL, 44, True)], c, TEAL, 0.12)
        if t >= 52:
            c = ease((t - 52) / 0.4)
            panel_card(ctx, 604, 170, [("Spaces at the start and end go,", WHITE, 34, False),
                                       ("double spaces become one", WHITE, 34, False)], c)
        cap(ctx, t, "In a spare cell, =LEN(A3) counts the characters", 37.5, 40.6)
        cap(ctx, t, "6, not 5: there's a hidden space at the end", 40.6, 42.5, RED)
        cap(ctx, t, "Wrap the lookup value in TRIM", 42.5, 48)
        cap(ctx, t, "Fill it down and B-205 finds its price", 48, 52, TEAL)
        cap(ctx, t, "TRIM works in every version of Excel", 52, 56, MUTED)
    # ---- cause 3: numbers stored as text 56-76
    elif t < 76:
        head(ctx, t, "Cause 3", "Numbers stored as text", 56)
        after = t >= 69
        act = (0, 3, 0, 3) if 63 <= t < 72 else None
        xs = draw_sheet(ctx, t, staff_rows(after), active=act)
        fxbar(ctx, 80, FX_Y, 1760, [("=VLOOKUP(A2,$D$2:$E$5,2,FALSE)", INK)],
              ease((t - 56.3) / 0.3) * (1 - fade(t, 62.7, 72.3, 0.3)))
        box = cell_box(xs, 0, 3)
        if not after:
            green_corner(ctx, box)
        if 57.5 <= t < 63:
            c = ease((t - 58.5) / 0.3)
            outline(ctx, box, RED, c, 5)
            outline(ctx, cell_box(xs, 3, 5), TEAL, c, 5)
            panel_card(ctx, 236, 170, [('"1044"', RED, 44, True), ("in A3 is text", WHITE, 34, False)], c, RED, 0.10)
            panel_card(ctx, 430, 170, [("1044", TEAL, 44, True), ("in the list is a number", WHITE, 34, False)], c, TEAL, 0.12)
            d = ease((t - 61) / 0.4)
            panel_card(ctx, 624, 150, [("Numbers sit right, text sits left", YELLOW, 36, False)], d)
        if 63.5 <= t < 69:
            a = ease((t - 63.5) / 0.3)
            ix, iy = box[0] - 58, box[1] + 6
            warn_icon(ctx, ix, iy, a)
            if t >= 64.5:
                b = ease((t - 64.5) / 0.3)
                mx, my = ix, iy + 64
                ctx.set_source_rgba(1, 1, 1, b)
                rrect(ctx, mx, my, 520, 290, 12)
                ctx.fill()
                for i, s in enumerate(["Number Stored as Text", "Convert to Number", "Help on This Error", "Ignore Error"]):
                    y = my + 62 + i * 66
                    on = i == 1 and t >= 66
                    if on:
                        ctx.set_source_rgba(0.80, 0.92, 0.85, b)
                        ctx.rectangle(mx + 8, y - 44, 504, 62)
                        ctx.fill()
                    text(ctx, s, mx + 28, y, 32, MUTED if i == 0 else INK, bold=on or i == 0, align="left", alpha=b)
        if after:
            c = ease((t - 69) / 0.3)
            outline(ctx, cell_box(xs, 0, 3, 1, 3), TEAL, c, 5)
            panel_card(ctx, 236, 170, [("1044  →  Omar", TEAL, 44, True), ("a real number now", WHITE, 34, False)], c, TEAL, 0.12)
        if t >= 72:
            c = ease((t - 72) / 0.4)
            panel_card(ctx, 430, 170, [("A whole column?", WHITE, 40, False),
                                       ("Select it all, then convert once", TEAL, 36, False)], c)
        cap(ctx, t, "Staff IDs: 1044 is in the list, but still #N/A", 57.5, 61, RED)
        cap(ctx, t, "Text on the left, with a green triangle", 61, 63, YELLOW)
        cap(ctx, t, "Select it, click the warning sign, Convert to Number", 63, 69)
        cap(ctx, t, "Now the lookup works", 69, 72, TEAL)
        cap(ctx, t, "If the list holds the text, convert the list instead", 72, 76, MUTED)
    # ---- cause 4: really missing 76-98
    elif t < 98:
        head(ctx, t, "Cause 4", "It really isn't there", 76)
        res = fill_b(t, 91, TRIMMED, FINAL) if t >= 91 else TRIMMED
        typing = 85.5 <= t < 91
        act = (1, 2, 1, 2) if typing else (1, 2, 1, 6) if 91 <= t < 92.5 else None
        xs = draw_sheet(ctx, t, main_rows(res, typing_b2=typing), active=act)
        if t < 85.5:
            fxbar(ctx, 80, FX_Y, 1760, [(F_TRIM, INK)])
        elif t < 92:
            fxbar(ctx, 80, FX_Y, 1760, [(typed(F_IFERR, t, 86.0, 4.5), INK)])
        else:
            fxbar(ctx, 80, FX_Y, 1760, [(F_IFERR if t < 92.5 else F_XL, INK)])
        if 77.5 <= t < 85.5:
            c = ease((t - 78) / 0.3)
            outline(ctx, cell_box(xs, 0, 5), RED, c, 5)
            outline(ctx, cell_box(xs, 3, 2, 3, 6), BLUE, c, 4)
            panel_card(ctx, 236, 170, [("D-400", RED, 44, True), ("isn't in the price list", WHITE, 34, False)], c, RED, 0.10)
            d = ease((t - 82) / 0.4)
            panel_card(ctx, 430, 150, [("Should it be? Add it to the list", TEAL, 36, False)], d)
        if t >= 86:
            a = ease((t - 86.3) / 0.4)
            if t < 92.5:
                panel_card(ctx, 236, 170, [("IFERROR( ... ,\"Not in list\")", TEAL, 40, True),
                                           ("shows a message instead of #N/A", WHITE, 34, False)], a)
            else:
                panel_card(ctx, 236, 170, [("XLOOKUP", TEAL, 44, True),
                                           ("4th part = what to show if not found", WHITE, 34, False)], ease((t - 92.5) / 0.3))
        if t >= 91.5:
            c = ease((t - 91.5) / 0.3)
            outline(ctx, cell_box(xs, 1, 5), AMBER, c, 5)
        if t >= 95:
            c = ease((t - 95) / 0.4)
            panel_card(ctx, 430, 170, [("Add IFERROR last:", YELLOW, 40, False),
                                       ("it hides every error, even fixable ones", WHITE, 34, False)], c, YELLOW, 0.10)
        cap(ctx, t, "No typo, no spaces: D-400 just isn't in the list", 77.5, 82, RED)
        cap(ctx, t, "If it should be there, add it", 82, 85.5, TEAL)
        cap(ctx, t, "If not, show a friendly message with IFERROR", 85.5, 92.5)
        cap(ctx, t, "XLOOKUP needs Excel 2021, 2024 or Microsoft 365", 92.5, 95, MUTED)
        cap(ctx, t, "Fix causes 1 to 3 first", 95, 98, YELLOW)
    # ---- recap 98-108
    elif t < 108:
        head(ctx, t, "", "When a lookup shows #N/A", 98)
        items = [(99.0, "1", "Make sure it's an exact match (FALSE or 0)"),
                 (100.6, "2", "TRIM the lookup value"),
                 (102.2, "3", "Convert text to numbers"),
                 (103.8, "4", "Really missing? Add it, or use IFERROR")]
        for st, n, s in items:
            a = ease((t - st) / 0.35)
            if a <= 0:
                continue
            y = 300 + (int(n) - 1) * 150
            card(ctx, 80, y - 70, 1760, 120, a)
            tick(ctx, 160, y - 10, 38, a)
            text(ctx, s, 230, y + 4, 46, WHITE, align="left", alpha=a)
        cap(ctx, t, "Save this for the next #N/A", 105.2, 108, YELLOW)
    # ---- outro 108-117
    else:
        a = ease((t - 108) / 0.4)
        text(ctx, "Subscribe", LW / 2, 300, 110, WHITE, alpha=a, scale=pop((t - 108.2) / 0.5))
        text(ctx, "for a new Excel fix every week", LW / 2, 400, 60, TEAL, alpha=ease((t - 108.6) / 0.4))
        text(ctx, "Plus 1 quick Excel trick a day in Shorts", LW / 2, 480, 40, MUTED, bold=False,
             alpha=ease((t - 109.2) / 0.4))
        b = ease((t - 110) / 0.4)
        card(ctx, 460, 580, 1000, 210, b)
        text(ctx, "Which Excel error drives you mad?", LW / 2, 670, 50, WHITE, alpha=b)
        text(ctx, "Tell me in the comments", LW / 2, 745, 44, YELLOW, alpha=b)


# Narration: (visual start, visual end, spoken line, delay in seconds). Windows run back to back.
# Written for the ear: "V lookup", "A two", "N A", "L E N", so the voice says them clearly.
NARR = [
    (0, 8, "Is your V lookup showing an N A error, even though the value looks like it's right there? "
           "There are four usual causes, and each one has a quick fix.", 1.6),
    (8, 9.5, "Here's the setup.", 0.1),
    (9.5, 11, "Orders on the left, a price list on the right. And two of the lookups say N A.", 0.1),
    (11, 18, "It's almost always one of four things. An approximate match, extra spaces, "
             "numbers stored as text, or a value that really isn't in the list.", 0.1),
    (18, 19.5, "Cause one. Approximate match.", 0.2),
    (19.5, 24, "Look at the end of your V lookup. The last part should say FALSE, or zero. That means exact match.", 0.1),
    (24, 30, "Leave it off, and V lookup does an approximate match instead. That expects a sorted list, "
             "so on everyday data you can get N A, or even the wrong price.", 0.1),
    (30, 32, "Our formula already ends in FALSE, so that's not the problem here.", 0.1),
    (32, 36, "And if you use X lookup, it does an exact match by default.", 0.1),
    (36, 37.5, "Cause two. Extra spaces.", 0.2),
    (37.5, 40.6, "In a spare cell, type equals L E N, A three. It counts the characters, and it says six.", 0.1),
    (40.6, 42.5, "But B two oh five only has five. There's a hidden space at the end.", 0.1),
    (42.5, 48, "The fix is to wrap the lookup value in trim. Equals V lookup, open bracket, trim, A two, "
               "and the rest stays the same.", 0.1),
    (48, 52, "Fill it down, and B two oh five finds its price. Twelve.", 0.1),
    (52, 56, "Trim removes spaces from the start and the end, and turns double spaces into one.", 0.1),
    (56, 57.5, "Cause three. Numbers stored as text.", 0.2),
    (57.5, 61, "Here's a list of staff I Ds. Ten forty four is in the list, but the lookup still says N A.", 0.1),
    (61, 63, "See how it sits on the left, with a little green triangle? That means it's text. "
             "Real numbers line up on the right.", 0.1),
    (63, 69, "Select the cell, click the warning sign, and choose Convert to Number.", 0.1),
    (69, 72, "Now it's a real number, and the lookup finds Omar.", 0.1),
    (72, 76, "Got a whole column like this? Select it all first, and convert it in one go.", 0.1),
    (76, 77.5, "Cause four. The value really isn't there.", 0.2),
    (77.5, 82, "D four hundred has no spaces and no typos. It just isn't in the price list.", 0.1),
    (82, 85.5, "If it should be there, add it to the list.", 0.1),
    (85.5, 92.5, "If not, show a friendly message instead. Wrap the formula in if error, "
                 "and after a comma, type Not in list, in quotes.", 0.1),
    (92.5, 95, "With X lookup, you can put that message in the fourth part instead. "
               "X lookup needs Excel twenty twenty one, twenty twenty four, or Microsoft three six five.", 0.1),
    (95, 98, "One warning. Add if error last. It hides every error, even the ones you could fix.", 0.1),
    (98, 99, "So, when a lookup shows N A.", 0.2),
    (99, 100.6, "One. Make sure it's an exact match.", 0.1),
    (100.6, 102.2, "Two. Trim the spaces.", 0.1),
    (102.2, 103.8, "Three. Convert text to numbers.", 0.1),
    (103.8, 105.2, "Four. If it's really missing, add it, or use if error.", 0.1),
    (105.2, 108, "Save this video for the next time it happens.", 0.1),
    (108, 117, "If this helped, subscribe for a new Excel fix every week. "
               "And tell me in the comments. Which Excel error drives you mad?", 0.4),
]
assert all(a[1] == b[0] for a, b in zip(NARR, NARR[1:])) and NARR[-1][1] == DUR

SFX = dict(clicks=[38.0, 43.0, 48.0, 63.2, 64.5, 66.0, 67.0, 86.0, 91.0],
           whooshes=[0.0, 8.0, 18.0, 36.0, 56.0, 76.0, 92.5, 98.0, 108.0],
           pops=[9.5, 11.5, 13.0, 14.5, 16.0, 20.5, 24.2, 39.4, 58.5, 61.0, 72.0, 78.0, 95.0, 108.2],
           dings=[(49.0, 1319), (69.0, 1319), (91.5, 1175),
                  (99.0, 1047), (100.6, 1175), (102.2, 1319), (103.8, 1568)])


if __name__ == "__main__":
    out = sys.argv[1]
    cache = os.path.join(os.path.dirname(os.path.abspath(out)), "tts_cache")
    voices = tts_lines([n[2] for n in NARR], cache, voice=os.environ.get("GT_VOICE", "af_heart"))
    tl = Timeline(NARR, voices)
    real_frame = lambda ctx, t: frame(ctx, tl.visual(t))
    print(f"length with narration: {tl.dur:.1f}s")
    if len(sys.argv) > 2:
        # stills are given in visual seconds so they line up with the scene plan above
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
