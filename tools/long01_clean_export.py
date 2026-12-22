"""Long video 01 (horizontal, about 2:45 with narration): clean a messy export in 4 steps.
Needs GT_TTS_DIR with kokoro-q8.onnx + voices.npz (see PRODUCTION.md, "Long videos").
Run stills:  python3 tools/long01_clean_export.py stills/l1 3 12 25 45 60 66 80 88 98 108
Render:      python3 tools/long01_clean_export.py outL01   -> outL01.mp4"""
import sys
from gt_long import *

DUR = 113.0
MUSIC = 1002            # its own track (lofi); not shared with any Short
S, SX, SY = 0.72, 80, 236
PX, PW = 1080, 760      # right-hand panel

RAW = [("  north", "anna lee ", 1200), ("South", "BEN  OKAFOR", 950), ("north ", "Anna Lee", 1200),
       ("east", "chen wu", 780), ("SOUTH", "ben okafor", 640), ("East ", "Dana Ruiz", 1100),
       ("north", "  Raj Patel", 870), ("south", "Ben Okafor", 950)]


def trim(s):            # Excel TRIM: drop leading/trailing spaces, squeeze inner runs to one
    return " ".join(w for w in s.split(" ") if w)


def proper(s):          # Excel PROPER for plain words: capital first letter, rest lower case
    return " ".join(w[:1].upper() + w[1:].lower() for w in s.split(" "))


CLEAN = [(proper(trim(a)), proper(trim(b)), n) for a, b, n in RAW]
DEDUP, DUPS = [], []
for i, r in enumerate(CLEAN):
    if r in DEDUP:
        DUPS.append(i)
    else:
        DEDUP.append(r)
REGIONS = list(dict.fromkeys(r[0] for r in DEDUP))
TOTALS = {g: sum(n for a, b, n in DEDUP if a == g) for g in REGIONS}
assert DUPS == [2, 7] and len(DEDUP) == 6 and REGIONS == ["North", "South", "East"]
assert TOTALS == {"North": 2070, "South": 1590, "East": 1880}
LAST = len(DEDUP) + 1   # last data row after duplicates are removed (row 7)

HDR = ["Region", "Rep", "Sales"]
W5 = [220, 300, 190, 230, 300]
W6 = [220, 300, 190, 70, 220, 200]
L, R = "left", "right"


def dots(s):
    """Show the spaces TRIM would remove as dots so viewers can see them."""
    lead = len(s) - len(s.lstrip(" "))
    core = s.strip(" ")
    tail = len(s) - lead - len(core)
    out, prev = "", ""
    for ch in core:
        out += "·" if ch == " " and prev == " " else ch
        prev = ch
    return "·" * lead + out + "·" * tail


def money(n):
    return f"{n:,}"


def hrow(extra=()):
    return [(h, INK, L if i < 2 else R, True) for i, h in enumerate(HDR)] + list(extra)


def raw_rows(flag=None, d=0, e=0, clean_ab=False):
    """flag: 'space' | 'caps' -> colour the messy cells red. d, e: how many helper rows are filled."""
    rows = [hrow([("", INK, L, True), ("", INK, L, True)])]
    for i, (a, b, n) in enumerate(RAW):
        ca, cb, _ = CLEAN[i]
        if clean_ab:
            cells = [(ca, GOOD, L, False), (cb, GOOD, L, False)]
        else:
            ha = (flag == "space" and a != a.strip()) or (flag == "caps" and a.strip() != proper(a.strip()))
            hb = (flag == "space" and b != trim(b)) or (flag == "caps" and trim(b) != proper(trim(b)))
            cells = [(dots(a), DRED if ha else INK, L, False), (dots(b), DRED if hb else INK, L, False)]
        cells.append((money(n), INK, R, False))
        cells.append((ca, GOOD, L, False) if i < d else None)
        cells.append((cb, GOOD, L, False) if i < e else None)
        rows.append(cells)
    return rows


def ded_rows(n_e=0, n_f=0):
    rows = [hrow([None, ("Region", INK, L, True) if n_e >= 0 else None, ("Total", INK, R, True)])]
    for i, (a, b, n) in enumerate(DEDUP):
        cells = [(a, INK, L, False), (b, INK, L, False), (money(n), INK, R, False), None,
                 (REGIONS[i], BLUE, L, True) if i < min(n_e, 3) else None,
                 (money(TOTALS[REGIONS[i]]), GOOD, R, True) if i < min(n_f, 3) else None]
        rows.append(cells)
    return rows


def draw_sheet(ctx, t, colw, rows, letters="ABCDE", active=None, ants=None, alpha=1.0):
    ctx.save()
    ctx.translate(SX, SY)
    ctx.scale(S, S)
    xs = sheet(ctx, 0, 0, colw, rows, active=active, ants=ants, t=t, alpha=alpha, letters=letters)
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


def fill_count(t, start, per=0.22, total=8):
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


def summary_card(ctx, x, y, a):
    card(ctx, x, y, 520, 330, a)
    text(ctx, "Region", x + 40, y + 70, 36, MUTED, align="left", alpha=a)
    text(ctx, "Total", x + 480, y + 70, 36, MUTED, align="right", alpha=a)
    for i, g in enumerate(REGIONS):
        yy = y + 150 + i * 70
        text(ctx, g, x + 40, yy, 40, WHITE, align="left", alpha=a)
        text(ctx, money(TOTALS[g]), x + 480, yy, 40, TEAL, align="right", alpha=a)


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


def frame(ctx, t):
    # ---- hook 0-7
    if t < 7:
        a = ease(t / 0.5)
        draw_sheet(ctx, t, W5[:3], raw_rows(), letters="ABC", alpha=0.35 + 0.25 * a)
        text(ctx, "Messy data export?", 1460, 330, 70, WHITE, alpha=a, scale=pop(t / 0.5))
        text(ctx, "Clean it in 4 steps", 1460, 430, 70, TEAL, alpha=ease((t - 0.6) / 0.4),
             scale=pop((t - 0.6) / 0.5))
        summary_card(ctx, 1200, 520, ease((t - 2.2) / 0.5))
        cap(ctx, t, "From this mess to a clean summary, no add-ins", 3.2, 7)
    # ---- the problem 7-19
    elif t < 19:
        head(ctx, t, "", "The problem", 7)
        flag = "space" if 8 <= t < 10.5 else "caps" if 10.5 <= t < 13 else None
        xs = draw_sheet(ctx, t, W5, raw_rows(flag))
        if 13 <= t < 15.5:
            for i in (0, 2):
                tint(ctx, cell_box(xs, 0, i + 2, 2), YELLOW, 0.28)
            for i in (1, 7):
                tint(ctx, cell_box(xs, 0, i + 2, 2), RED, 0.22)
        issue_list(ctx, t, [(8, "Extra spaces", RED), (10.5, "Random capitals", RED),
                            (13, "Duplicate rows", YELLOW), (15.5, "Need totals by region", TEAL)])
        cap(ctx, t, "Spaces you can't see break lookups", 8, 10.5)
        cap(ctx, t, "north, North, SOUTH... all mixed up", 10.5, 13, WHITE)
        cap(ctx, t, "These rows are repeats, once the text is tidy", 13, 15.5, YELLOW)
        cap(ctx, t, "And someone wants totals by region", 15.5, 19, TEAL)
    # ---- step 1: PROPER(TRIM()) 19-38
    elif t < 38:
        head(ctx, t, "Step 1", "Fix spaces and capitals", 19)
        d = fill_count(t, 24.8) if t >= 24.2 else 0
        d = max(d, 1 if t >= 24.2 else 0)
        e = max(fill_count(t, 31.0), 1 if t >= 30.4 else 0)
        act = (3, 2, 3, 2) if t < 24.8 else (3, 2, 3, 9) if t < 26.6 else (4, 2, 4, 2) if t < 31.0 else (4, 2, 4, 9)
        if t >= 33:
            act = None
        xs = draw_sheet(ctx, t, W5, raw_rows(d=d, e=e), active=act)
        f1, f2 = "=PROPER(TRIM(A2))", "=PROPER(TRIM(B2))"
        if t < 26.6:
            fxbar(ctx, PX, 236, PW, [(typed(f1, t, 20.6, 3.0), INK)])
        elif t < 33:
            fxbar(ctx, PX, 236, PW, [(typed(f2, t, 27.0, 3.0), INK)])
        a = ease((t - 21.5) / 0.4)
        card(ctx, PX, 340, PW, 150, a)
        text(ctx, "TRIM", PX + 40, 408, 44, TEAL, align="left", mono=True, alpha=a)
        text(ctx, "removes extra spaces", PX + 40, 462, 36, WHITE, bold=False, align="left", alpha=a)
        b = ease((t - 23.0) / 0.4)
        card(ctx, PX, 520, PW, 150, b)
        text(ctx, "PROPER", PX + 40, 588, 44, TEAL, align="left", mono=True, alpha=b)
        text(ctx, "gives every word one capital", PX + 40, 642, 36, WHITE, bold=False, align="left", alpha=b)
        if t >= 33:
            c = ease((t - 33) / 0.4)
            card(ctx, PX, 700, PW, 170, c, tint=TEAL, op=0.12)
            text(ctx, "BEN ·OKAFOR", PX + 40, 770, 38, RED, align="left", mono=True, alpha=c)
            text(ctx, "Ben Okafor", PX + 40, 835, 38, TEAL, align="left", mono=True, alpha=c)
            text(ctx, "→", PX + 560, 805, 60, WHITE, alpha=c)
            outline(ctx, cell_box(xs, 1, 3), RED, c)
            outline(ctx, cell_box(xs, 4, 3), TEAL, c)
        cap(ctx, t, "In a spare column, type =PROPER(TRIM(A2))", 20.2, 24.4)
        cap(ctx, t, "Double-click the fill handle to copy it down", 24.4, 27)
        cap(ctx, t, "Same again for the names in column B", 27, 33)
        cap(ctx, t, "Spaces gone, every name written the same way", 33, 38, TEAL)
    # ---- step 2: paste values 38-53
    elif t < 53:
        head(ctx, t, "Step 2", "Paste them back as values", 38)
        clean = t >= 46.5
        helpers = 8 if t < 48.8 else 0
        rows = raw_rows(d=helpers, e=helpers, clean_ab=clean)
        ants = (3, 2, 4, 9) if 39.5 <= t < 46.5 else None
        act = (3, 2, 4, 9) if 39.5 <= t < 42 else (0, 2, 1, 9) if 42 <= t < 48.5 else (3, 1, 4, 9) if t < 50.5 else None
        alpha = 1.0
        xs = draw_sheet(ctx, t, W5, rows, active=act, ants=ants, alpha=alpha)
        if 48.5 <= t < 48.8:
            tint(ctx, cell_box(xs, 3, 1, 4, 9), RED, 0.25)
        keys(ctx, t, ["Ctrl", "C"], 39.6, PX + PW / 2, 260) if t < 42 else None
        if 42 <= t < 46.5:
            keys(ctx, t, ["Ctrl", "Alt", "V"], 42.2, PX + PW / 2, 260)
            a = ease((t - 43.2) / 0.3)
            dialog(ctx, PX + 110, 420, 540, 360, "Paste Special", a)
            for i, s in enumerate(["All", "Formulas", "Values", "Formats"]):
                y = 540 + i * 62
                on = s == "Values" and t >= 44.4
                ctx.set_source_rgba(*(SELB if on else GRID), a)
                ctx.arc(PX + 160, y - 10, 14, 0, 2 * math.pi)
                ctx.fill()
                text(ctx, s, PX + 192, y, 32, INK, bold=on, align="left", alpha=a)
            button(ctx, PX + 470, 700, "OK", a, pressed=t >= 45.8)
        if t >= 46.5:
            c = ease((t - 46.5) / 0.4)
            card(ctx, PX, 300, PW, 200, c)
            text(ctx, "Plain text now,", PX + 40, 380, 44, WHITE, align="left", alpha=c)
            text(ctx, "not formulas", PX + 40, 445, 44, TEAL, align="left", alpha=c)
        if t >= 48.8:
            c = ease((t - 48.8) / 0.4)
            card(ctx, PX, 530, PW, 150, c)
            text(ctx, "Helper columns deleted", PX + 40, 618, 40, WHITE, align="left", alpha=c)
        cap(ctx, t, "Select the clean columns and copy", 39.2, 42)
        cap(ctx, t, "Click A2, then Paste Special, Values", 42, 46.5)
        cap(ctx, t, "The tidy text replaces the messy text", 46.5, 48.8, TEAL)
        cap(ctx, t, "Now delete the helper columns", 48.8, 51.5)
        cap(ctx, t, "Mac: Ctrl+Cmd+V opens Paste Special", 51.5, 53, MUTED)
    # ---- step 3: remove duplicates 53-70
    elif t < 70:
        head(ctx, t, "Step 3", "Remove duplicates", 53)
        gone = t >= 63
        if not gone:
            rows = raw_rows(clean_ab=True)
            for r in rows[1:]:
                r[3] = r[4] = None
            act = (0, 1, 2, 9) if t >= 54.4 else None
            xs = draw_sheet(ctx, t, W5, rows, active=act)
            if t >= 61:
                for i in DUPS:
                    tint(ctx, cell_box(xs, 0, i + 2, 2), RED, 0.3 * ease((t - 61) / 0.3))
        else:
            rows = [hrow([None, None])] + [[(a, INK, L, False), (b, INK, L, False), (money(n), INK, R, False),
                                            None, None] for a, b, n in DEDUP]
            xs = draw_sheet(ctx, t, W5, rows)
        if 55.5 <= t < 61:
            a = ease((t - 55.5) / 0.3)
            ctx.set_source_rgba(1, 1, 1, 0.1 * a)
            rrect(ctx, PX, 236, PW, 80, 14)
            ctx.fill()
            for i, s in enumerate(["Home", "Insert", "Data", "View"]):
                on = s == "Data"
                text(ctx, s, PX + 70 + i * 170, 288, 34, TEAL if on else MUTED, align="left", alpha=a)
            b = ease((t - 56.4) / 0.3)
            ctx.set_source_rgba(*TEAL, b)
            rrect(ctx, PX, 340, 400, 70, 14)
            ctx.fill()
            text(ctx, "Remove Duplicates", PX + 200, 387, 32, BG, alpha=b)
            c = ease((t - 57.2) / 0.3)
            dialog(ctx, PX + 60, 440, 640, 420, "Remove Duplicates", c)
            checkbox(ctx, PX + 100, 560, "My data has headers", True, c)
            for i, s in enumerate(HDR):
                checkbox(ctx, PX + 130, 640 + i * 56, s, t >= 58.2 + 0.3 * i, c)
            button(ctx, PX + 510, 780, "OK", c, pressed=t >= 60.4)
        if gone:
            c = ease((t - 63) / 0.3)
            dialog(ctx, PX, 300, PW, 260, "Microsoft Excel", c)
            text(ctx, "2 duplicate values found and removed;", PX + 40, 430, 32, INK, bold=False, align="left", alpha=c)
            text(ctx, "6 unique values remain.", PX + 40, 480, 32, INK, bold=False, align="left", alpha=c)
            d = ease((t - 66) / 0.4)
            card(ctx, PX, 600, PW, 190, d, tint=YELLOW, op=0.12)
            text(ctx, "This only worked because", PX + 40, 680, 38, WHITE, align="left", alpha=d)
            text(ctx, "the text was cleaned first", PX + 40, 740, 38, YELLOW, align="left", alpha=d)
        cap(ctx, t, "Select the whole list", 54, 55.5)
        cap(ctx, t, "Data tab, then Remove Duplicates", 55.5, 58)
        cap(ctx, t, "Keep every column ticked", 58, 61)
        cap(ctx, t, "Rows that match exactly get removed", 61, 63)
        cap(ctx, t, "2 repeats gone, 6 rows left", 63, 66, TEAL)
        cap(ctx, t, "Before step 1, Excel saw these as different", 66, 70, YELLOW)
    # ---- step 4: UNIQUE + SUMIFS 70-94
    elif t < 94:
        head(ctx, t, "Step 4", "Totals by region", 70)
        n_e = 3 if t >= 75.6 else 0
        n_f = 0 if t < 82.2 else 1 if t < 83.2 else fill_count(t, 83.2, 0.25, 3)
        act = (4, 2, 4, 2) if 71.6 <= t < 76.6 else (5, 2, 5, 2) if 76.6 <= t < 83.2 else (5, 2, 5, 4) if t < 85 else None
        xs = draw_sheet(ctx, t, W6, ded_rows(n_e, n_f), letters="ABCDEF", active=act)
        if n_e:
            outline(ctx, cell_box(xs, 4, 2, 4, 4), BLUE, ease((t - 75.6) / 0.3), 4)
        fu, fs = "=UNIQUE(A2:A7)", "=SUMIFS($C$2:$C$7,$A$2:$A$7,E2)"
        assert LAST == 7
        if 71.6 <= t < 76.6:
            fxbar(ctx, PX, 236, PW, [(typed(fu, t, 72.2, 2.4), INK)])
        elif 76.6 <= t < 85:
            fxbar(ctx, PX, 236, PW, [(typed(fs, t, 77.0, 4.0), INK)])
        a = ease((t - 73) / 0.4)
        card(ctx, PX, 340, PW, 150, a)
        text(ctx, "UNIQUE", PX + 40, 408, 44, TEAL, align="left", mono=True, alpha=a)
        text(ctx, "lists each region once", PX + 40, 462, 36, WHITE, bold=False, align="left", alpha=a)
        b = ease((t - 78) / 0.4)
        card(ctx, PX, 520, PW, 150, b)
        text(ctx, "SUMIFS", PX + 40, 588, 44, TEAL, align="left", mono=True, alpha=b)
        text(ctx, "adds the sales for each one", PX + 40, 642, 36, WHITE, bold=False, align="left", alpha=b)
        if 80 <= t < 85:
            keys(ctx, t, ["F4"], 80.3, PX + PW / 2, 720)
        if t >= 85:
            c = ease((t - 85) / 0.4)
            outline(ctx, cell_box(xs, 4, 1, 5, 4), TEAL, c, 6)
            card(ctx, PX, 700, PW, 150, c, tint=TEAL, op=0.12)
            text(ctx, "Change a sale and", PX + 40, 765, 38, WHITE, align="left", alpha=c)
            text(ctx, "the totals update", PX + 40, 820, 38, TEAL, align="left", alpha=c)
        cap(ctx, t, "In E2, type =UNIQUE(A2:A7)", 72, 76.6)
        cap(ctx, t, "In F2, SUMIFS adds the sales for that region", 76.6, 80)
        cap(ctx, t, "Press F4 to add the $ signs so the ranges stay put", 80, 82.6)
        cap(ctx, t, "Fill it down", 82.6, 85)
        cap(ctx, t, "A clean summary in about 2 minutes", 85, 90, TEAL)
        cap(ctx, t, "UNIQUE needs Excel 2021, 2024 or Microsoft 365", 90, 94, MUTED)
    # ---- recap 94-104
    elif t < 104:
        head(ctx, t, "", "Clean any export in 4 steps", 94)
        items = [(95.0, "1", "=PROPER(TRIM()) fixes spaces and capitals"),
                 (96.6, "2", "Paste Special, Values, then delete helpers"),
                 (98.2, "3", "Data tab, Remove Duplicates"),
                 (99.8, "4", "UNIQUE and SUMIFS for the totals")]
        for st, n, s in items:
            a = ease((t - st) / 0.35)
            if a <= 0:
                continue
            y = 300 + (int(n) - 1) * 150
            card(ctx, 80, y - 70, 1760, 120, a)
            tick(ctx, 160, y - 10, 38, a)
            text(ctx, s, 230, y + 4, 46, WHITE, align="left", alpha=a)
        cap(ctx, t, "Save this video for the next messy file", 101, 104, YELLOW)
    # ---- outro 104-113
    else:
        a = ease((t - 104) / 0.4)
        text(ctx, "Subscribe", LW / 2, 300, 110, WHITE, alpha=a, scale=pop((t - 104.2) / 0.5))
        text(ctx, "for a new Excel fix every week", LW / 2, 400, 60, TEAL, alpha=ease((t - 104.6) / 0.4))
        text(ctx, "Plus 1 quick Excel trick a day in Shorts", LW / 2, 480, 40, MUTED, bold=False,
             alpha=ease((t - 105.2) / 0.4))
        b = ease((t - 106) / 0.4)
        card(ctx, 460, 580, 1000, 210, b)
        text(ctx, "What messy sheet should I fix next?", LW / 2, 670, 50, WHITE, alpha=b)
        text(ctx, "Tell me in the comments", LW / 2, 745, 44, YELLOW, alpha=b)


# Narration: (visual start, visual end, spoken line, delay in seconds). Windows run back to back.
# Written for the ear: "A two" not "A2", "sum ifs" not "SUMIFS", so the voice says them clearly.
NARR = [
    (0, 7, "Got a messy export like this? Extra spaces, random capitals, and the same rows twice. "
           "Let's turn it into a clean summary, in four simple steps.", 1.6),
    (7, 8, "Here's what's wrong.", 0.1),
    (8, 10.5, "First, hidden spaces. You can't see them, but they break lookups and totals.", 0.1),
    (10.5, 13, "Second, the capitals are all over the place. North, north, south, all mixed up.", 0.1),
    (13, 15.5, "Third, once the text is tidy, some of these rows turn out to be repeats.", 0.1),
    (15.5, 19, "And on top of that, someone wants a total for each region.", 0.1),
    (19, 20.2, "Step one. Fix the spaces and the capitals.", 0.2),
    (20.2, 24.4, "Click a spare column, and type equals proper, open bracket, trim, A two.", 0.1),
    (24.4, 27, "Press Enter, then double click the fill handle to copy it down.", 0.1),
    (27, 33, "Trim removes the extra spaces, and proper gives every word one capital letter. "
             "Do the same for the names in column B.", 0.1),
    (33, 38, "Look at row three. Ben, with a double space, Okafor, is now simply, Ben Okafor.", 0.1),
    (38, 39.2, "Step two. Put the clean text back.", 0.2),
    (39.2, 42, "Select the two new columns, and press Control C to copy.", 0.1),
    (42, 46.5, "Click A two, press Control, Alt, V, for Paste Special. Choose Values, and click OK.", 0.1),
    (46.5, 48.8, "Now columns A and B hold the tidy text, as plain values, not formulas.", 0.1),
    (48.8, 53, "So you can delete the helper columns. On a Mac, Paste Special is Control, Command, V.", 0.1),
    (53, 54, "Step three. Remove the duplicates.", 0.2),
    (54, 55.5, "Select the whole list.", 0.1),
    (55.5, 58, "Go to the Data tab, and click Remove Duplicates.", 0.1),
    (58, 61, "Leave every column ticked, so only rows that match completely are removed. Then click OK.", 0.1),
    (61, 63, "These two rows are exact repeats.", 0.1),
    (63, 66, "Excel removes them, and tells you. Two duplicates found, six unique values remain.", 0.1),
    (66, 70, "And here's the key point. This only works because we cleaned the text first. "
             "Before step one, Excel saw these rows as different.", 0.1),
    (70, 72, "Step four. Totals by region.", 0.2),
    (72, 76.6, "In E two, type equals unique, A two to A seven. It lists each region once.", 0.1),
    (76.6, 80, "In F two, use sum ifs. Add up column C, where column A matches the region in E two.", 0.1),
    (80, 82.6, "Press F four on each range to add the dollar signs, so they stay put when you copy it.", 0.1),
    (82.6, 85, "Then fill it down.", 0.1),
    (85, 90, "And there it is. A clean summary. If a sale changes, the totals update by themselves.", 0.1),
    (90, 94, "Just note, unique needs Excel twenty twenty one, twenty twenty four, or Microsoft three six five.", 0.1),
    (94, 95, "So, to clean any export.", 0.2),
    (95, 96.6, "One. Proper and trim fix the text.", 0.1),
    (96.6, 98.2, "Two. Paste it back as values.", 0.1),
    (98.2, 99.8, "Three. Remove duplicates.", 0.1),
    (99.8, 101, "Four. Unique and sum ifs build the totals.", 0.1),
    (101, 104, "Save this video for the next messy file you get.", 0.1),
    (104, 113, "If this helped, subscribe for a new Excel fix every week. "
               "And tell me in the comments. What messy sheet should I fix next?", 0.4),
]
assert all(a[1] == b[0] for a, b in zip(NARR, NARR[1:])) and NARR[-1][1] == DUR

SFX = dict(clicks=[24.2, 25.0, 30.4, 31.0, 39.6, 42.2, 44.4, 45.8, 54.4, 56.4, 58.2, 58.5, 58.8, 60.4,
                   75.6, 80.3, 82.2, 83.2],
           whooshes=[0.0, 7.0, 19.0, 38.0, 46.5, 53.0, 63.0, 70.0, 85.0, 94.0, 104.0],
           pops=[8.0, 10.5, 13.0, 15.5, 33.0, 48.8, 63.0, 75.6, 85.0, 104.2],
           dings=[(24.4, 1175), (31.2, 1319), (46.6, 1047), (63.2, 1319), (82.4, 1175),
                  (95.0, 1047), (96.6, 1175), (98.2, 1319), (99.8, 1568)])


if __name__ == "__main__":
    out = sys.argv[1]
    cache = os.path.join(os.path.dirname(os.path.abspath(out)), "tts_cache")
    voices = tts_lines([n[2] for n in NARR], cache, voice=os.environ.get("GT_VOICE", "af_heart"))
    tl = Timeline(NARR, voices)
    real_frame = lambda ctx, t: frame(ctx, tl.visual(t))
    print(f"length with narration: {tl.dur:.1f}s")
    if len(sys.argv) > 2:
        render_long(real_frame, tl.dur, out, [float(x) for x in sys.argv[2:]])
    else:
        render_long(real_frame, tl.dur, out + "_v.mp4")
        sfx = sfx_track(tl.dur, clicks=[tl.real(x) for x in SFX["clicks"]],
                        whooshes=[tl.real(x) for x in SFX["whooshes"]], pops=[tl.real(x) for x in SFX["pops"]],
                        dings=[(tl.real(x), f) for x, f in SFX["dings"]])
        vo, env = tl.voice_track()
        bed, lead = theme_stems(tl.dur)
        mix_long(out + ".wav", tl.dur, vo, env, bed, lead, sfx)
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
