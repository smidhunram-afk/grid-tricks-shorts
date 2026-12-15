"""Tiny good-deed story: The Parking Inspector Who Paid the Meter. Original characters, toon look."""
import sys, math, wave
import numpy as np
import cairocffi as cairo
from gt_engine import W, H, FPS, SR, TE, clamp, ease, pop, rrect, render, mux, make_music, font, text

DUR = 28.0
OUT = (0.08, 0.08, 0.10)
NAVY = (0.16, 0.22, 0.42)
NAVY_D = (0.11, 0.15, 0.30)
HEAD = (0.97, 0.96, 0.94)
HEAD_D = (0.84, 0.83, 0.82)
ROAD_Y, PATH_Y = 1360, 1020


def lerp(a, b, k):
    return a + (b - a) * k


def outline_fill(ctx, light, dark=None, split=None, lw=7):
    """Cel shading: fill light, overlay hard-edged dark half, then black outline."""
    path = ctx.copy_path()
    ctx.set_source_rgb(*light)
    ctx.fill_preserve()
    if dark is not None and split is not None:
        ctx.save()
        ctx.clip_preserve()
        ctx.new_path()
        ctx.set_source_rgb(*dark)
        ctx.rectangle(split, -5000, 10000, 10000)
        ctx.fill()
        ctx.restore()
        ctx.new_path()
        ctx.append_path(path)
    ctx.set_source_rgb(*OUT)
    ctx.set_line_width(lw)
    ctx.stroke()


def scene(ctx):
    # sky
    g = cairo.LinearGradient(0, 0, 0, PATH_Y)
    g.add_color_stop_rgb(0, 0.62, 0.80, 0.95)
    g.add_color_stop_rgb(1, 0.86, 0.92, 0.97)
    ctx.set_source(g)
    ctx.paint()
    # buildings
    cols = [((0.93, 0.80, 0.62), (0.82, 0.68, 0.52)), ((0.70, 0.82, 0.76), (0.58, 0.70, 0.64)),
            ((0.92, 0.70, 0.66), (0.80, 0.58, 0.55))]
    for i, x in enumerate((-40, 360, 740)):
        light, dark = cols[i]
        ctx.rectangle(x, 420 + (i % 2) * 60, 420, PATH_Y - 420 - (i % 2) * 60)
        outline_fill(ctx, light, dark, x + 330, 6)
        for r in range(3):
            for c in range(3):
                wx, wy = x + 50 + c * 120, 520 + (i % 2) * 60 + r * 140
                ctx.rectangle(wx, wy, 80, 100)
                outline_fill(ctx, (0.55, 0.72, 0.88), (0.45, 0.60, 0.78), wx + 55, 5)
    # cafe awning + sign
    ctx.rectangle(380, 900, 380, 60)
    outline_fill(ctx, (0.85, 0.25, 0.25), (0.70, 0.18, 0.18), 700, 6)
    text(ctx, "CAFE", 570, 948, 44, (1, 1, 1))
    # footpath
    ctx.rectangle(0, PATH_Y, W, ROAD_Y - PATH_Y)
    outline_fill(ctx, (0.86, 0.86, 0.84), None, None, 6)
    ctx.set_source_rgba(0, 0, 0, 0.12)
    ctx.set_line_width(3)
    for k in range(-6, 14):
        ctx.move_to(k * 110, PATH_Y)
        ctx.line_to(k * 110 - 140, ROAD_Y)
    ctx.stroke()
    # kerb + road
    ctx.rectangle(0, ROAD_Y, W, 30)
    outline_fill(ctx, (0.70, 0.70, 0.68), None, None, 6)
    ctx.rectangle(0, ROAD_Y + 30, W, H - ROAD_Y)
    ctx.set_source_rgb(0.30, 0.31, 0.34)
    ctx.fill()
    ctx.set_source_rgb(0.95, 0.85, 0.35)
    for k in range(5):
        ctx.rectangle(40 + k * 240, 1800, 140, 18)
        ctx.fill()


def car(ctx, paper=0.0):
    x, y = 20, 1330
    ctx.new_path()
    rrect(ctx, x, y, 560, 190, 40)
    outline_fill(ctx, (0.25, 0.60, 0.85), (0.18, 0.47, 0.70), x + 400)
    ctx.new_path()
    rrect(ctx, x + 110, y - 110, 330, 130, 40)
    outline_fill(ctx, (0.25, 0.60, 0.85), (0.18, 0.47, 0.70), x + 400)
    for wx in (x + 140, x + 290):
        ctx.new_path()
        rrect(ctx, wx, y - 85, 130, 90, 18)
        outline_fill(ctx, (0.78, 0.90, 0.98), (0.65, 0.80, 0.92), wx + 95, 5)
    for wx in (x + 120, x + 440):
        ctx.new_path()
        ctx.arc(wx, y + 190, 58, 0, 2 * math.pi)
        outline_fill(ctx, (0.15, 0.15, 0.17))
        ctx.new_path()
        ctx.arc(wx, y + 190, 24, 0, 2 * math.pi)
        outline_fill(ctx, (0.75, 0.75, 0.78), None, None, 4)
    if paper > 0:  # note under the wiper (front window)
        ctx.save()
        ctx.translate(x + 330, y - 45)
        ctx.rotate(-0.15)
        ctx.scale(paper, paper)
        ctx.new_path()
        ctx.rectangle(-30, -22, 60, 44)
        outline_fill(ctx, (1, 1, 0.95), None, None, 3)
        ctx.restore()


def meter(ctx, t, state):
    x = 680
    ctx.new_path()
    ctx.rectangle(x - 10, 1080, 20, 260)
    outline_fill(ctx, (0.55, 0.56, 0.6), (0.42, 0.43, 0.48), x + 2, 5)
    ctx.new_path()
    rrect(ctx, x - 75, 940, 150, 170, 26)
    outline_fill(ctx, (0.30, 0.32, 0.38), (0.22, 0.24, 0.29), x + 40, 6)
    ctx.new_path()
    rrect(ctx, x - 55, 965, 110, 60, 10)
    if state == "expired":
        on = int(t * 3) % 2 == 0
        outline_fill(ctx, (0.95, 0.25, 0.2) if on else (0.5, 0.12, 0.1), None, None, 4)
        text(ctx, "0:00", x, 1008, 34, (1, 1, 1))
    else:
        outline_fill(ctx, (0.25, 0.85, 0.45), None, None, 4)
        text(ctx, "58 min", x, 1008, 30, (0.05, 0.25, 0.1))


def person(ctx, x, y, t, walking, hat="cap", body=NAVY, body_d=NAVY_D, mood="flat", facing=1, scale=1.0, wave=0.0, tip=0.0, write=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(scale * facing, scale)
    bob = 10 * abs(math.sin(t * 9)) if walking else 2 * math.sin(t * 2)
    ctx.translate(0, -bob)
    # legs
    sw = math.sin(t * 9) * 22 if walking else 0
    for s in (-1, 1):
        ctx.new_path()
        rrect(ctx, s * 30 - 18 + s * sw * 0.5, -10, 36, 110, 14)
        outline_fill(ctx, (0.15, 0.17, 0.22), None, None, 6)
    # body
    ctx.new_path()
    rrect(ctx, -85, -260, 170, 260, 50)
    outline_fill(ctx, body, body_d, 30)
    # buttons
    ctx.set_source_rgb(0.95, 0.80, 0.3)
    for k in range(3):
        ctx.arc(0, -205 + k * 55, 8, 0, 2 * math.pi)
        ctx.fill()
    # arms
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for s in (-1, 1):
        ang = sw * 0.02 * s
        if s == 1 and wave > 0:
            ang = -2.3 + 0.4 * math.sin(t * 10)
        if s == 1 and write > 0:
            ang = -1.0 + 0.15 * math.sin(t * 25)
        if s == 1 and tip > 0:
            ang = -2.7
        ex, ey = s * 85 + math.sin(ang) * 120 * s, -220 + math.cos(ang) * 120
        ctx.set_source_rgb(*OUT)
        ctx.set_line_width(30)
        ctx.move_to(s * 75, -220)
        ctx.line_to(ex, ey)
        ctx.stroke()
        ctx.set_source_rgb(*body)
        ctx.set_line_width(18)
        ctx.move_to(s * 75, -220)
        ctx.line_to(ex, ey)
        ctx.stroke()
        if s == 1 and write > 0:  # notepad
            ctx.new_path()
            ctx.rectangle(ex - 10, ey - 70, 70, 90)
            outline_fill(ctx, (1, 1, 0.94), None, None, 4)
    # head
    hy = -360 - (12 if tip > 0 else 0) * 0
    ctx.new_path()
    ctx.arc(0, hy, 120, 0, 2 * math.pi)
    outline_fill(ctx, HEAD, HEAD_D, 55)
    # face (deadpan): flat brows, half-lid eyes, little mouth
    ctx.set_source_rgb(*OUT)
    ctx.set_line_width(7)
    blink = (t % 3.3) < 0.12
    for s in (-1, 1):
        ex = s * 42 + 10
        ctx.new_path()
        if blink:
            ctx.move_to(ex - 18, hy - 5)
            ctx.line_to(ex + 18, hy - 5)
            ctx.stroke()
        else:
            ctx.arc(ex, hy - 5, 13, 0, 2 * math.pi)
            ctx.fill()
            ctx.set_source_rgb(*HEAD)
            ctx.rectangle(ex - 16, hy - 22, 32, 12)  # heavy lids
            ctx.fill()
            ctx.set_source_rgb(*OUT)
        ctx.new_path()
        if mood == "sad":
            ctx.move_to(ex - 22, hy - 40 + s * 8)
            ctx.line_to(ex + 22, hy - 40 - s * 8)
        else:
            ctx.move_to(ex - 22, hy - 36)
            ctx.line_to(ex + 22, hy - 36)
        ctx.stroke()
    ctx.new_path()
    if mood == "happy":
        ctx.arc(10, hy + 30, 30, 0.3, math.pi - 0.3)
    elif mood == "sad":
        ctx.arc_negative(10, hy + 70, 28, -0.5, -math.pi + 0.5)
    else:
        ctx.move_to(-10, hy + 45)
        ctx.line_to(30, hy + 42)
    ctx.stroke()
    # hat
    if hat == "cap":
        lift = 40 if tip > 0 else 0
        ctx.new_path()
        rrect(ctx, -100, hy - 145 - lift, 200, 70, 24)
        outline_fill(ctx, NAVY, NAVY_D, 50)
        ctx.new_path()
        rrect(ctx, -10, hy - 92 - lift, 150, 26, 12)
        outline_fill(ctx, (0.08, 0.10, 0.18), None, None, 6)
        ctx.new_path()
        ctx.arc(0, hy - 112 - lift, 14, 0, 2 * math.pi)
        outline_fill(ctx, (0.95, 0.80, 0.3), None, None, 4)
    else:  # beanie
        ctx.new_path()
        ctx.arc(0, hy - 55, 118, math.pi, 2 * math.pi)
        ctx.close_path()
        outline_fill(ctx, (0.95, 0.55, 0.2), (0.82, 0.42, 0.12), 50)
        ctx.new_path()
        ctx.arc(0, hy - 180, 22, 0, 2 * math.pi)
        outline_fill(ctx, (1, 0.9, 0.7), None, None, 5)
    if mood == "sweat":
        ctx.new_path()
        ctx.arc(-110, hy - 40 + (t * 120) % 60, 12, 0, 2 * math.pi)
        outline_fill(ctx, (0.6, 0.85, 1), None, None, 3)
    ctx.restore()


def note_card(ctx, t, start):
    k = ease((t - start) / 0.5)
    if k <= 0:
        return
    ctx.set_source_rgba(0, 0, 0, 0.45 * k)
    ctx.paint()
    ctx.save()
    ctx.translate(W / 2, 820)
    ctx.rotate(-0.04)
    ctx.scale(k, k)
    ctx.new_path()
    ctx.rectangle(-380, -300, 760, 600)
    outline_fill(ctx, (1, 0.99, 0.92), None, None, 7)
    ctx.set_source_rgba(0.45, 0.6, 0.9, 0.35)
    ctx.set_line_width(2)
    for i in range(7):
        ctx.move_to(-350, -200 + i * 70)
        ctx.line_to(350, -200 + i * 70)
    ctx.stroke()
    ctx.restore()
    lines = ["Your meter ran out.", "I topped it up.", "Have a good day."]
    ctx.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for i, l in enumerate(lines):
        kk = clamp((t - start - 0.6 - i * 0.9) / 0.8)
        if kk <= 0:
            continue
        ctx.set_font_size(86)
        e = TE(ctx, l)
        x0 = W / 2 - e.width / 2 - e.x_bearing
        ctx.save()
        ctx.rectangle(x0 - 10, 680 + i * 140 - 95, (e.x_advance + 20) * kk, 140)
        ctx.clip()
        ctx.set_source_rgb(0.12, 0.2, 0.5)
        ctx.move_to(x0, 680 + i * 140)
        ctx.show_text(l)
        ctx.restore()
    kk = ease((t - start - 3.4) / 0.4)
    if kk > 0:  # coin doodle
        ctx.new_path()
        ctx.arc(W / 2 + 250, 1030, 40 * kk, 0, 2 * math.pi)
        outline_fill(ctx, (0.98, 0.80, 0.25), None, None, 5)
        text(ctx, "$", W / 2 + 250, 1046, 46 * kk + 1, (0.5, 0.35, 0.05))


def caption(ctx, s, t, a, b, col=(1, 1, 1)):
    if not (a <= t < b):
        return
    k = ease((t - a) / 0.25) * (1 - ease((t - b + 0.25) / 0.25))
    font(ctx, 60)
    bw = TE(ctx, s).x_advance + 70
    ctx.set_source_rgba(0, 0, 0, 0.6 * k)
    rrect(ctx, W / 2 - bw / 2, 160, bw, 100, 26)
    ctx.fill()
    text(ctx, s, W / 2, 230, 60, col, alpha=k)


def frame(ctx, t):
    scene(ctx)
    paper = ease((t - 9.6) / 0.3) if t > 9.6 else 0
    meter(ctx, t, "expired" if t < 18.2 else "ok")
    # inspector (stands right of the meter, faces the car)
    if t < 3.0:
        person(ctx, lerp(1250, 870, ease(t / 3.0)), 1300, t, True, facing=-1)
    elif t < 10.0:
        person(ctx, 870, 1300, t, False, facing=-1, write=1.0 if 6.0 < t < 9.2 else 0.0)
    elif t < 12.0:
        person(ctx, lerp(870, 1300, ease((t - 10.0) / 2.0)), 1300, t, True)
    elif 20.5 < t < 25.5:
        person(ctx, 330, 1150, t, False, scale=0.5, tip=1.0 if t > 21.3 else 0.0)
    # owner hurries in from the right and stops by the meter
    green, green_d = (0.35, 0.65, 0.35), (0.26, 0.52, 0.27)
    if 11.5 <= t < 14.5:
        ox = lerp(1250, 870, ease((t - 11.5) / 1.6))
        person(ctx, ox, 1300, t, t < 13.1, hat="beanie", body=green, body_d=green_d,
               mood="sweat" if t < 13.4 else "sad", facing=-1)
    elif 14.5 <= t < DUR:
        mood = "sad" if t < 18.2 else "happy"
        person(ctx, 870, 1300, t, False, hat="beanie", body=green, body_d=green_d, mood=mood, facing=-1,
               wave=1.0 if 21.6 < t < 25.0 else 0.0)
    car(ctx, paper)
    if 14.6 <= t < 18.0:
        note_card(ctx, t, 14.6)
    # captions
    a = ease(t / 0.4)
    if t < 3.0:
        caption(ctx, "The parking inspector", t, 0, 3.0)
    caption(ctx, "Meter: expired.", t, 3.2, 5.8)
    caption(ctx, "*writes something*", t, 6.0, 9.4)
    caption(ctx, "...", t, 9.6, 11.5)
    caption(ctx, "Oh no. A ticket?", t, 12.6, 14.5, (1.0, 0.85, 0.3))
    caption(ctx, "Wait...", t, 18.2, 20.4, (1.0, 0.85, 0.3))
    caption(ctx, "*tips cap*", t, 21.4, 24.0)
    if t >= 24.6:
        k = ease((t - 24.6) / 0.4)
        ctx.set_source_rgba(0, 0, 0, 0.55 * k)
        ctx.paint()
        text(ctx, "Be the inspector.", W / 2, 820, 96, (1, 1, 1), alpha=k, scale=pop((t - 24.6) / 0.5))
        text(ctx, "Follow for tiny good deeds", W / 2, 960, 56, (1.0, 0.85, 0.3), alpha=k)


def audio(path):
    n = int(SR * DUR)
    sfx = np.zeros(n)
    rng = np.random.default_rng(11)

    def add(at, sig, g):
        i = int(at * SR)
        if 0 <= i < n:
            j = min(n, i + len(sig))
            sfx[i:j] += sig[: j - i] * g

    def step():
        L = int(0.06 * SR)
        x = np.arange(L) / SR
        return rng.standard_normal(L) * np.exp(-x * 70) * 0.6 + np.sin(2 * np.pi * 120 * x) * np.exp(-x * 50)

    for a, b in ((0.1, 3.0), (10.0, 12.0)):
        tt_ = a
        while tt_ < b:
            add(tt_, step(), 0.25)
            tt_ += 0.35
    tt_ = 11.6
    while tt_ < 13.1:  # owner hurrying
        add(tt_, step(), 0.3)
        tt_ += 0.22
    # pen scribble
    L = int(3.0 * SR)
    x = np.arange(L) / SR
    scr = rng.standard_normal(L) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 6 * x)))
    scr = np.diff(scr, prepend=0) * 0.15
    add(6.1, scr, 0.35)
    # paper rustle
    L = int(0.5 * SR)
    pr = np.diff(rng.standard_normal(L), prepend=0) * np.exp(-np.arange(L) / SR * 6)
    add(9.6, pr, 0.2)
    add(14.6, pr, 0.25)

    def ding(f, at, g=0.25):
        L = int(0.8 * SR)
        x = np.arange(L) / SR
        add(at, (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(2 * np.pi * f * 2.76 * x)) * np.exp(-x * 5), g)

    ding(1568, 18.2)  # meter shows time
    ding(2093, 17.0, 0.18)  # coin
    ding(1319, 24.6)
    music = make_music(DUR, 15)  # pluck style, its own track
    music /= np.max(np.abs(music)) + 1e-6
    mix = music * 0.35 + sfx
    mix /= np.max(np.abs(mix)) / 0.9
    pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        audio(out + ".wav")
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
