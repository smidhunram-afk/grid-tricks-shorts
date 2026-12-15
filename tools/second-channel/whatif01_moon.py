"""What if the Moon disappeared? Two original characters, narrated (voices 2 & 5), ducked music."""
import sys, os, math, wave, subprocess, random
import numpy as np
import cairocffi as cairo
from gt_engine import W, H, FPS, SR, TE, clamp, ease, pop, rrect, render, mux, make_music, font, text

VOICE = {"star": "slt", "owl": "bdl"}  # voice 2 (woman, US) and voice 5 (man, US)
EQ = ("highpass=f=110,equalizer=f=300:t=q:w=1.5:g=-6,equalizer=f=2800:t=q:w=1.2:g=4,"
      "equalizer=f=5000:t=q:w=1.5:g=5,aexciter=amount=2:drive=4:blend=0:freq=4500:ceil=16000,"
      "treble=g=4:f=9000,deesser=i=0.4,acompressor=threshold=-22dB:ratio=3.5:attack=3:release=50")
SCRIPT = [
    ("star", "What if the Moon disappeared tonight?", "hook"),
    ("owl", "First, the night gets dark. Really dark. The Moon is the brightest thing in our night sky.", "dark"),
    ("star", "That's it?", "dark"),
    ("owl", "Not even close. The Moon pulls on the oceans and makes most of the tides. The Sun's pull on the sea is less than half as strong.", "tides"),
    ("star", "So, smaller tides?", "tides"),
    ("owl", "Much smaller. And sea life feels it. On the Great Barrier Reef, corals time their once a year spawning by the Moon.", "coral"),
    ("star", "And in the long run?", "tilt"),
    ("owl", "The Moon helps keep Earth's tilt steady. Without it, over millions of years, the tilt could wobble a lot more, and the seasons could get wilder.", "tilt"),
    ("star", "Okay. Please stay, Moon.", "end"),
]
TMP = "/tmp/whatif_tts"
os.makedirs(TMP, exist_ok=True)


def tts(i, who, line):
    raw, out = f"{TMP}/{i}_raw.wav", f"{TMP}/{i}.wav"
    subprocess.run(["RHVoice-test", "-p", VOICE[who], "-q", "max", "-R", "48000", "-o", raw], input=line.encode(),
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"aresample=48000,{EQ}",
                    "-ar", "48000", "-ac", "1", out], check=True)
    with wave.open(out) as w:
        d = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    idx = np.where(np.abs(d) > 0.02)[0]
    return d[max(0, idx[0] - 800): idx[-1] + 2400] if len(idx) else d


LINES, CLIPS, t = [], [], 1.2
for i, (who, line, scene) in enumerate(SCRIPT):
    d = tts(i, who, line)
    dur = len(d) / SR
    LINES.append((who, t, t + dur, line, scene))
    CLIPS.append((t, d))
    t += dur + 0.5
END_SPEECH = t
DUR = round(t + 3.6, 1)

ENV = []
for st, d in CLIPS:
    win = int(0.02 * SR)
    n = len(d) // win
    e = np.sqrt((d[: n * win].reshape(n, win) ** 2).mean(axis=1))
    ENV.append(e / (e.max() + 1e-6))


def current(t):
    for i, (who, s, e, line, scene) in enumerate(LINES):
        if s <= t < e:
            return i
    prev = [i for i, l in enumerate(LINES) if l[1] <= t]
    return prev[-1] if prev else 0


def mouth(who, t):
    for i, (w_, s, e, line, scene) in enumerate(LINES):
        if w_ == who and s <= t < e:
            k = int((t - s) / 0.02)
            return float(np.clip(ENV[i][k] * 1.4, 0, 1)) if k < len(ENV[i]) else 0.0
    return 0.0


def scene_start(name):
    for who, s, e, line, scene in LINES:
        if scene == name:
            return s
    return 0


# ---------------- drawing ----------------
random.seed(3)
STARS = [(random.uniform(0, W), random.uniform(0, 1150), random.uniform(1.5, 4), random.uniform(0, 6.28)) for _ in range(140)]
MOON_GONE = LINES[0][2] - 0.2


def sky(ctx, t, dark):
    g = cairo.LinearGradient(0, 0, 0, H)
    top = (0.05, 0.07, 0.20)
    bot = (0.16, 0.12, 0.33)
    g.add_color_stop_rgb(0, *[c * (1 - 0.6 * dark) for c in top])
    g.add_color_stop_rgb(1, *[c * (1 - 0.6 * dark) for c in bot])
    ctx.set_source(g)
    ctx.paint()
    for x, y, r, ph in STARS:
        a = 0.5 + 0.5 * math.sin(t * 2 + ph)
        ctx.set_source_rgba(1, 1, 0.9, (0.35 + 0.65 * a) * (0.6 + 0.4 * dark))
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()


def moon(ctx, t):
    k = clamp((t - MOON_GONE) / 1.2)
    if k >= 1:
        return
    x, y, r = 820, 300, 120 * (1 - 0.3 * ease(k))
    for i in range(6, 0, -1):
        ctx.set_source_rgba(1, 1, 0.85, 0.05 * (1 - k))
        ctx.arc(x, y, r + i * 22, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgba(0.96, 0.95, 0.86, 1 - k)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgba(0.82, 0.80, 0.72, 1 - k)
    for cx, cy, cr in ((-40, -30, 26), (35, 20, 18), (-10, 50, 14)):
        ctx.arc(x + cx * r / 120, y + cy * r / 120, cr * r / 120, 0, 2 * math.pi)
        ctx.fill()
    if k > 0:  # sparkle burst as it vanishes
        for i in range(12):
            ang = i * math.pi / 6
            d = 60 + 260 * ease(k)
            ctx.set_source_rgba(1, 1, 0.8, 1 - k)
            ctx.arc(x + math.cos(ang) * d, y + math.sin(ang) * d, 8 * (1 - k) + 2, 0, 2 * math.pi)
            ctx.fill()


def earth(ctx, x, y, r, tilt=23.4):
    ctx.set_source_rgb(0.18, 0.45, 0.85)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.set_source_rgb(0.25, 0.70, 0.35)
    for cx, cy, a, b in ((-0.35, -0.2, 0.32, 0.22), (0.3, 0.25, 0.28, 0.2), (0.15, -0.45, 0.18, 0.12)):
        ctx.save()
        ctx.translate(x + cx * r, y + cy * r)
        ctx.scale(a * r, b * r)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
    ang = math.radians(tilt)
    ctx.set_source_rgba(1, 1, 1, 0.85)
    ctx.set_line_width(6)
    ctx.move_to(x - math.sin(ang) * r * 1.35, y - math.cos(ang) * r * 1.35)
    ctx.line_to(x + math.sin(ang) * r * 1.35, y + math.cos(ang) * r * 1.35)
    ctx.stroke()


def panel_tides(ctx, t, k):
    x, y = W / 2, 760
    bulge = 1.0 - 0.6 * ease(clamp((t - (scene_start("tides") + 3.0)) / 2.5))
    ctx.set_source_rgba(0.3, 0.6, 1.0, 0.45 * k)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(150 + 90 * bulge, 150)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    ctx.push_group()
    earth(ctx, x, y, 140)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(k)
    text(ctx, "tide bulge", x, y - 220, 44, (0.7, 0.85, 1), alpha=k)


def panel_coral(ctx, t, k):
    base = 1000
    rng = random.Random(7)
    cols = [(0.98, 0.45, 0.55), (1.0, 0.7, 0.3), (0.6, 0.4, 0.95), (0.3, 0.85, 0.75)]
    ctx.set_source_rgba(0.04, 0.22, 0.38, 0.85 * k)
    rrect(ctx, 80, 560, W - 160, 470, 40)
    ctx.fill()
    for i in range(9):
        cx = 150 + i * 95
        c = cols[i % 4]
        ctx.set_source_rgba(*c, k)
        ctx.set_line_width(14)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(3):
            ang = -math.pi / 2 + (j - 1) * 0.45
            ctx.move_to(cx, base)
            ctx.line_to(cx + math.cos(ang) * 110, base + math.sin(ang) * 140)
        ctx.stroke()
    s = scene_start("coral")
    for i in range(70):
        px = 140 + rng.random() * (W - 280)
        sp = rng.uniform(40, 90)
        py = base - 30 - ((t - s) * sp + rng.random() * 400) % 420
        ctx.set_source_rgba(1, 0.9, 0.95, 0.8 * k)
        ctx.arc(px, py, 5, 0, 2 * math.pi)
        ctx.fill()


def panel_tilt(ctx, t, k):
    s = scene_start("tilt")
    wob = 23.4 + 18 * math.sin((t - s) * 1.6) * ease(clamp((t - s - 3.5) / 2))
    ctx.push_group()
    earth(ctx, W / 2, 780, 170, wob)
    ctx.pop_group_to_source()
    ctx.paint_with_alpha(k)
    text(ctx, f"tilt {wob:4.1f}°", W / 2, 1040, 52, (0.8, 0.9, 1), alpha=k)


def star_char(ctx, t):
    m = mouth("star", t)
    x, y = 250, 1360 + 8 * math.sin(t * 2.2)
    R, r = 120, 55
    ctx.set_source_rgb(1.0, 0.84, 0.25)
    for i in range(11):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = R if i % 2 == 0 else r
        (ctx.move_to if i == 0 else ctx.line_to)(x + math.cos(ang) * rad, y + math.sin(ang) * rad)
    ctx.close_path()
    ctx.fill()
    for dx in (-22, 22):
        ctx.set_source_rgb(1, 1, 1)
        ctx.arc(x + dx, y - 12, 15, 0, 2 * math.pi)
        ctx.fill()
        ctx.set_source_rgb(0.1, 0.1, 0.15)
        ctx.arc(x + dx + 4, y - 10, 8, 0, 2 * math.pi)
        ctx.fill()
    ctx.set_source_rgb(0.45, 0.12, 0.12)
    ctx.save()
    ctx.translate(x, y + 22)
    ctx.scale(14, max(3, 16 * m))
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()


def owl_char(ctx, t):
    m = mouth("owl", t)
    x, y = 800, 1380
    # branch
    ctx.set_source_rgb(0.32, 0.22, 0.14)
    ctx.set_line_width(26)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(560, 1500)
    ctx.line_to(1080, 1470)
    ctx.stroke()
    bob = 6 * abs(math.sin(t * 8)) if m > 0.1 else 0
    y -= bob
    ctx.set_source_rgb(0.55, 0.38, 0.24)
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(130, 160)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    ctx.set_source_rgb(0.80, 0.66, 0.48)
    ctx.save()
    ctx.translate(x, y + 40)
    ctx.scale(85, 100)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    ctx.fill()
    for s in (-1, 1):  # ear tufts
        ctx.set_source_rgb(0.45, 0.30, 0.18)
        ctx.move_to(x + s * 60, y - 140)
        ctx.line_to(x + s * 120, y - 200)
        ctx.line_to(x + s * 110, y - 110)
        ctx.close_path()
        ctx.fill()
    blink = (t % 4.1) < 0.12
    for dx in (-55, 55):
        ctx.set_source_rgb(1, 1, 1)
        ctx.save()
        ctx.translate(x + dx, y - 50)
        ctx.scale(1, 0.12 if blink else 1)
        ctx.arc(0, 0, 46, 0, 2 * math.pi)
        ctx.restore()
        ctx.fill()
        if not blink:
            ctx.set_source_rgb(1.0, 0.72, 0.15)
            ctx.arc(x + dx, y - 50, 28, 0, 2 * math.pi)
            ctx.fill()
            ctx.set_source_rgb(0.08, 0.08, 0.1)
            ctx.arc(x + dx - 8, y - 48, 15, 0, 2 * math.pi)
            ctx.fill()
    # beak opens with speech
    ctx.set_source_rgb(0.95, 0.65, 0.15)
    ctx.move_to(x - 18, y - 10)
    ctx.line_to(x + 18, y - 10)
    ctx.line_to(x, y + 18)
    ctx.close_path()
    ctx.fill()
    if m > 0.05:
        ctx.set_source_rgb(0.85, 0.5, 0.1)
        ctx.move_to(x - 14, y + 4 + 14 * m)
        ctx.line_to(x + 14, y + 4 + 14 * m)
        ctx.line_to(x, y + 26 + 14 * m)
        ctx.close_path()
        ctx.fill()


def captions(ctx, t):
    i = current(t)
    who, s, e, line, scene = LINES[i]
    if not (s <= t < e + 0.25):
        return
    words = line.split()
    # show the line in chunks of ~5 words, timed across the clip
    chunks = [" ".join(words[k:k + 5]) for k in range(0, len(words), 5)]
    k = min(len(chunks) - 1, int((t - s) / max(0.01, e - s) * len(chunks)))
    col = (1.0, 0.86, 0.3) if who == "star" else (1, 1, 1)
    font(ctx, 62)
    bw = TE(ctx, chunks[k]).x_advance + 70
    ctx.set_source_rgba(0, 0, 0, 0.55)
    rrect(ctx, W / 2 - bw / 2, 1585, bw, 100, 24)
    ctx.fill()
    text(ctx, chunks[k], W / 2, 1655, 62, col)


def frame(ctx, t):
    dark = ease(clamp((t - MOON_GONE) / 1.5))
    sky(ctx, t, dark)
    moon(ctx, t)
    i = current(t)
    scene = LINES[i][4]
    a = ease(t / 0.5)
    if t < LINES[1][1]:
        text(ctx, "What if the Moon", W / 2, 640, 92, (1, 1, 1), alpha=a, scale=pop(t / 0.5))
        text(ctx, "disappeared?", W / 2, 760, 110, (1.0, 0.85, 0.3), alpha=a, scale=pop((t - 0.2) / 0.5))
    for name, fn in (("tides", panel_tides), ("coral", panel_coral), ("tilt", panel_tilt)):
        s = scene_start(name)
        nxt = [l[1] for l in LINES if l[1] > s and l[4] != name]
        e = nxt[0] if nxt else DUR
        if s - 0.2 <= t < e:
            k = ease((t - s + 0.2) / 0.5) * (1 - ease((t - e + 0.4) / 0.4))
            fn(ctx, t, k)
    if scene == "dark" and t < scene_start("tides"):
        k = ease((t - LINES[1][1]) / 0.5)
        text(ctx, "brightest thing", W / 2, 700, 70, (0.85, 0.85, 1), alpha=k * 0.9)
        text(ctx, "in our night sky: gone", W / 2, 790, 70, (0.85, 0.85, 1), alpha=k * 0.9)
    star_char(ctx, t)
    owl_char(ctx, t)
    if t >= END_SPEECH - 0.2:
        k = ease((t - END_SPEECH + 0.2) / 0.4)
        ctx.set_source_rgba(0.05, 0.05, 0.12, 0.85 * k)
        rrect(ctx, 90, 520, W - 180, 520, 40)
        ctx.fill()
        text(ctx, "Follow for a new", W / 2, 680, 70, (1, 1, 1), alpha=k, scale=pop((t - END_SPEECH) / 0.5))
        text(ctx, "What if...? every day", W / 2, 790, 76, (1.0, 0.85, 0.3), alpha=k, scale=pop((t - END_SPEECH - 0.2) / 0.5))
        text(ctx, "Which one next? Comment below", W / 2, 920, 46, (0.8, 0.8, 0.95), alpha=k)
    else:
        captions(ctx, t)


def audio(path):
    n = int(SR * DUR)
    voice = np.zeros(n)
    for st, d in CLIPS:
        i = int(st * SR)
        voice[i:i + len(d)] += d[: max(0, n - i)]
    # music ducks under narration: smooth envelope of "voice present"
    present = np.zeros(n)
    for (w_, s, e, line, sc) in LINES:
        present[int(s * SR):int(e * SR)] = 1
    k = int(0.25 * SR)
    smooth = np.convolve(present, np.ones(k) / k, mode="same")
    music = make_music(DUR, 20)  # its own track (different from the other samples)
    music /= np.max(np.abs(music)) + 1e-6
    music *= 0.32 - 0.27 * np.clip(smooth, 0, 1)  # loud between lines, low while narrating
    # vanish whoosh
    L = int(1.0 * SR)
    x = np.arange(L) / SR
    sweep = np.sin(2 * np.pi * np.cumsum(1200 * np.exp(-x * 3) + 200) / SR) * np.exp(-x * 2.5)
    i = int(MOON_GONE * SR)
    music[i:i + L] += sweep[: max(0, n - i)] * 0.15
    mix = voice * 0.95 + music
    mix /= np.max(np.abs(mix)) / 0.9
    pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    out = sys.argv[1]
    print("duration", DUR, [(l[0], round(l[1], 1), round(l[2], 1), l[4]) for l in LINES])
    if len(sys.argv) > 2:
        render(frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(frame, DUR, out + "_v.mp4")
        audio(out + ".wav")
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
