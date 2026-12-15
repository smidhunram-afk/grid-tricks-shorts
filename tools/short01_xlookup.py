import cairocffi as cairo, subprocess, math, sys

W, H, FPS, DUR = 1080, 1920, 30, 27.0
SANS, MONO = "Inter", "DejaVu Sans Mono"

BG = (0.06, 0.09, 0.16)
WHITE = (1, 1, 1)
MUTED = (0.62, 0.68, 0.78)
RED = (0.96, 0.36, 0.36)
TEAL = (0.18, 0.83, 0.75)
BLUE = (0.30, 0.55, 0.98)
GREEN = (0.20, 0.78, 0.40)
YELLOW = (1.0, 0.84, 0.25)
GRID = (0.80, 0.83, 0.88)
HEAD = (0.93, 0.94, 0.96)
INK = (0.12, 0.14, 0.18)

ROWS = [
    ("INV-1001", "Alpha Supplies", "1,250.00"),
    ("INV-1002", "Bright Office Co", "480.50"),
    ("INV-1003", "Coast Freight", "2,310.00"),
    ("INV-1004", "Delta Electrical", "3,775.20"),
    ("INV-1005", "Echo Print", "615.00"),
    ("INV-1006", "Fern Fuel", "1,980.40"),
    ("INV-1007", "Grove Catering", "845.75"),
]
X0, Y0 = 80, 640
COLW = [70, 250, 370, 230]
RH = 72
VLOOK = '=VLOOKUP(F2,A2:C8,3,FALSE)'
XLOOK = '=XLOOKUP(F2,A2:A8,C2:C8,"Not found")'


from collections import namedtuple
_E=namedtuple('E','x_bearing y_bearing width height x_advance y_advance')
def TE(ctx, s):
    return _E(*ctx.text_extents(s))


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def pop(t):
    # 0..1 → overshoot scale
    t = clamp(t)
    return 1 + 0.18 * math.sin(t * math.pi) * (1 - t) if t < 1 else 1


def font(ctx, size, bold=True, mono=False):
    ctx.select_font_face(MONO if mono else SANS, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)


def text(ctx, s, x, y, size, color, bold=True, align="center", alpha=1.0, mono=False, scale=1.0):
    font(ctx, size * scale, bold, mono)
    ext = TE(ctx, s)
    if align == "center":
        tx = x - (ext.width / 2 + ext.x_bearing)
    elif align == "right":
        tx = x - ext.x_advance
    else:
        tx = x
    ctx.set_source_rgba(*color, alpha)
    ctx.move_to(tx, y)
    ctx.show_text(s)
    return ext.x_advance


def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()


def col_x(i):
    return X0 + sum(COLW[:i])


def title(ctx, t, line1, line2, c2, start):
    a = ease((t - start) / 0.35)
    s = pop((t - start) / 0.5)
    text(ctx, line1, W / 2, 250, 78, WHITE, alpha=a, scale=s)
    text(ctx, line2, W / 2, 360, 104, c2, alpha=a, scale=s)


def caption(ctx, t, s, start, end, color=WHITE):
    if not (start <= t < end):
        return
    a = ease((t - start) / 0.25) * (1 - ease((t - (end - 0.25)) / 0.25))
    font(ctx, 52)
    ext = TE(ctx, s)
    bw = ext.x_advance + 70
    ctx.set_source_rgba(0, 0, 0, 0.55 * a)
    rrect(ctx, W / 2 - bw / 2, 1585, bw, 96, 22)
    ctx.fill()
    text(ctx, s, W / 2, 1650, 52, color, alpha=a, scale=pop((t - start) / 0.4))


def sheet(ctx, t, formula, typed, hl_a, hl_c, hl_all, hl_row, result, alpha):
    if alpha <= 0:
        return
    ctx.push_group()
    # formula bar
    fx_y = Y0 - 110
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, fx_y, sum(COLW), 74, 12)
    ctx.fill()
    text(ctx, "fx", X0 + 24, fx_y + 48, 30, MUTED, align="left")
    shown = formula[:typed]
    # colour the ranges as they are typed
    font(ctx, 29, True, True)
    x = X0 + 80
    for i, ch in enumerate(shown):
        col = INK
        seg = formula
        for rng, c in (("A2:A8", BLUE), ("C2:C8", GREEN), ("A2:C8", RED)):
            k = seg.find(rng)
            if k != -1 and k <= i < k + len(rng):
                col = c
        ctx.set_source_rgb(*col)
        ctx.move_to(x, fx_y + 48)
        ctx.show_text(ch)
        x += TE(ctx, ch).x_advance
    if typed < len(formula) and int(t * 3) % 2 == 0 or (typed == len(formula) and int(t * 2) % 2 == 0):
        ctx.set_source_rgb(*INK)
        ctx.rectangle(x + 2, fx_y + 18, 3, 40)
        ctx.fill()

    # grid
    total_w = sum(COLW)
    ctx.set_source_rgb(*WHITE)
    rrect(ctx, X0, Y0, total_w, RH * 8, 12)
    ctx.fill()
    ctx.set_source_rgb(*HEAD)
    ctx.rectangle(X0, Y0, total_w, RH)
    ctx.fill()
    ctx.rectangle(X0, Y0, COLW[0], RH * 8)
    ctx.fill()

    # highlights
    def fill_col(ci, c, a):
        if a <= 0:
            return
        ctx.set_source_rgba(*c, 0.22 * a)
        ctx.rectangle(col_x(ci), Y0 + RH, COLW[ci], RH * 7)
        ctx.fill()
        ctx.set_source_rgba(*c, a)
        ctx.set_line_width(5)
        ctx.rectangle(col_x(ci), Y0 + RH, COLW[ci], RH * 7)
        ctx.stroke()

    fill_col(1, BLUE, hl_a)
    fill_col(3, GREEN, hl_c)
    if hl_all > 0:
        ctx.set_source_rgba(*RED, 0.15 * hl_all)
        ctx.rectangle(col_x(1), Y0 + RH, COLW[1] + COLW[2] + COLW[3], RH * 7)
        ctx.fill()
        ctx.set_source_rgba(*RED, hl_all)
        ctx.set_line_width(5)
        ctx.rectangle(col_x(1), Y0 + RH, COLW[1] + COLW[2] + COLW[3], RH * 7)
        ctx.stroke()
    if hl_row > 0:
        ctx.set_source_rgba(*YELLOW, 0.45 * hl_row)
        ctx.rectangle(col_x(1), Y0 + RH * 4, total_w - COLW[0], RH)
        ctx.fill()

    ctx.set_source_rgb(*GRID)
    ctx.set_line_width(2)
    for r in range(1, 8):
        ctx.move_to(X0, Y0 + RH * r)
        ctx.line_to(X0 + total_w, Y0 + RH * r)
    for c in range(1, 4):
        ctx.move_to(col_x(c), Y0)
        ctx.line_to(col_x(c), Y0 + RH * 8)
    ctx.stroke()

    for i, h in enumerate(["A", "B", "C"]):
        text(ctx, h, col_x(i + 1) + COLW[i + 1] / 2, Y0 + 47, 28, MUTED)
    for r in range(1, 8):
        text(ctx, str(r + 1), X0 + COLW[0] / 2, Y0 + RH * r + 47, 26, MUTED)
    hdr = ["Invoice", "Supplier", "Amount"]
    for i, h in enumerate(hdr):
        pass
    for r, row in enumerate(ROWS):
        y = Y0 + RH * (r + 1) + 47
        text(ctx, row[0], col_x(1) + 20, y, 28, INK, bold=False, align="left")
        text(ctx, row[1], col_x(2) + 20, y, 28, INK, bold=False, align="left")
        text(ctx, row[2], col_x(4) - 20, y, 28, INK, bold=False, align="right")

    # lookup panel
    py = Y0 + RH * 8 + 40
    pw = sum(COLW)
    ctx.set_source_rgb(0.12, 0.16, 0.26)
    rrect(ctx, X0, py, pw, 170, 16)
    ctx.fill()
    text(ctx, "F2  Invoice to find", X0 + 30, py + 60, 30, MUTED, bold=False, align="left")
    text(ctx, "INV-1004", X0 + pw - 30, py + 60, 34, YELLOW, align="right")
    text(ctx, "G2  Amount", X0 + 30, py + 130, 30, MUTED, bold=False, align="left")
    if result > 0:
        text(ctx, "3,775.20", X0 + pw - 30, py + 132, 42, TEAL, align="right",
             alpha=ease(result), scale=pop(result))
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(alpha)


def benefits(ctx, t):
    items = [(17.6, "No counting columns"), (19.0, "Looks left or right"), (20.4, "Built-in \"Not found\"")]
    a0 = ease((t - 17.0) / 0.4)
    ctx.set_source_rgba(*BG, 0.88 * a0)
    ctx.rectangle(0, 470, W, 1100)
    ctx.fill()
    for i, (st, s) in enumerate(items):
        a = ease((t - st) / 0.35)
        if a <= 0:
            continue
        y = 720 + i * 230
        ctx.set_source_rgba(*TEAL, a)
        ctx.arc(190, y - 22, 52, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgba(*BG, a)
        ctx.set_line_width(12)
        ctx.move_to(166, y - 22)
        ctx.line_to(184, y - 2)
        ctx.line_to(218, y - 44)
        ctx.stroke()
        text(ctx, s, 280, y, 58, WHITE, align="left", alpha=a)


def frame(ctx, t):
    ctx.set_source_rgb(*BG)
    ctx.paint()

    # progress bar keeps people watching
    ctx.set_source_rgb(*TEAL)
    ctx.rectangle(0, 0, W * t / DUR, 10)
    ctx.fill()

    if t < 3.0:
        title(ctx, t, "Still using", "VLOOKUP?", RED, 0.0)
        sheet(ctx, t, VLOOK, 0, 0, 0, 0, 0, 0, ease((t - 0.8) / 0.6) * 0.35)
        caption(ctx, t, "There's a faster way", 1.2, 3.0, YELLOW)
    elif t < 8.0:
        title(ctx, t, "The old way", "VLOOKUP", RED, 3.0)
        typed = int(clamp((t - 3.3) / 1.8) * len(VLOOK))
        sheet(ctx, t, VLOOK, typed, 0, 0, ease((t - 4.2) / 0.4), 0, 0, 1)
        caption(ctx, t, "Count the columns by hand?", 5.2, 6.6, WHITE)
        caption(ctx, t, "Insert a column = broken", 6.6, 8.0, RED)
    elif t < 17.0:
        title(ctx, t, "The new way", "XLOOKUP", TEAL, 8.0)
        typed = int(clamp((t - 8.3) / 3.2) * len(XLOOK))
        a = ease((t - 9.3) / 0.4)
        c = ease((t - 10.3) / 0.4)
        row = ease((t - 12.0) / 0.4)
        res = clamp((t - 12.6) / 0.5)
        sheet(ctx, t, XLOOK, typed, a, c, 0, row, res, 1)
        caption(ctx, t, "Look in this column", 9.4, 10.4, BLUE)
        caption(ctx, t, "Return from this one", 10.4, 12.0, GREEN)
        caption(ctx, t, "Done. No counting.", 12.6, 17.0, TEAL)
    elif t < 23.0:
        title(ctx, t, "Why it's", "BETTER", TEAL, 17.0)
        sheet(ctx, t, XLOOK, len(XLOOK), 1, 1, 0, 1, 1, 1)
        benefits(ctx, t)
    else:
        a = ease((t - 23.0) / 0.4)
        text(ctx, "Works in Excel 365 / 2021+", W / 2, 640, 44, MUTED, bold=False, alpha=a)
        text(ctx, "and Google Sheets", W / 2, 705, 44, MUTED, bold=False, alpha=a)
        text(ctx, "Follow for", W / 2, 930, 86, WHITE, alpha=a, scale=pop((t - 23.2) / 0.5))
        text(ctx, "1 Excel trick", W / 2, 1050, 96, TEAL, alpha=a, scale=pop((t - 23.4) / 0.5))
        text(ctx, "a day", W / 2, 1170, 86, WHITE, alpha=a, scale=pop((t - 23.6) / 0.5))
        caption(ctx, t, "Save this for later", 24.4, 27.1, YELLOW)


def main(out, only=None):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    if only is not None:
        for t in only:
            frame(ctx, t)
            surf.write_to_png(f"{out}_{t:05.1f}.png")
        return
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        frame(ctx, i / FPS)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    if len(sys.argv) > 2:
        main(sys.argv[1], [float(x) for x in sys.argv[2:]])
    else:
        main(sys.argv[1])
