import sys, math, random, colorsys, wave
import numpy as np
from gt_engine import *

DUR = 25.0
N = 120
SORT_START, SORT_END = 2.5, 19.5
SWEEP_END = 21.5

random.seed(11)
arr0 = list(range(1, N + 1))
random.shuffle(arr0)

# record merge sort writes
writes = []
a = arr0[:]


def msort(lo, hi):
    if hi - lo <= 1:
        return
    mid = (lo + hi) // 2
    msort(lo, mid)
    msort(mid, hi)
    merged = sorted(a[lo:hi])  # stable merge result
    left, right = a[lo:mid], a[mid:hi]
    i = j = 0
    k = lo
    while i < len(left) and j < len(right):
        v = left[i] if left[i] <= right[j] else right[j]
        if left[i] <= right[j]:
            i += 1
        else:
            j += 1
        a[k] = v
        writes.append((k, v))
        k += 1
    for v in left[i:] + right[j:]:
        a[k] = v
        writes.append((k, v))
        k += 1


msort(0, N)
assert a == sorted(arr0)

FRAMES_SORT = int((SORT_END - SORT_START) * FPS)
# precompute state per sort frame
states, active = [], []
cur = arr0[:]
per = len(writes) / FRAMES_SORT
wi = 0
for f in range(FRAMES_SORT):
    target = int(round((f + 1) * per))
    last = []
    while wi < min(target, len(writes)):
        k, v = writes[wi]
        cur[k] = v
        last.append(k)
        wi += 1
    states.append(cur[:])
    active.append(last)


def bar_color(v, light=0.55):
    r, g, b = colorsys.hls_to_rgb((v / N) * 0.8, light, 0.75)
    return (r, g, b)


X0, X1, YB, HMAX = 60, 1020, 1500, 900


def bars(ctx, arr, hi=(), sweep=-1, alpha=1.0):
    bw = (X1 - X0) / N
    for i, v in enumerate(arr):
        h = HMAX * v / N
        if i <= sweep:
            col = (0.25, 0.85, 0.45)
        elif i in hi:
            col = (1, 1, 1)
        else:
            col = bar_color(v)
        ctx.set_source_rgba(*col, alpha)
        ctx.rectangle(X0 + i * bw + 1, YB - h, bw - 2, h)
        ctx.fill()


def frame(ctx, t):
    if t < SORT_START:
        bars(ctx, arr0, alpha=ease(t / 0.6))
        a = ease((t - 0.2) / 0.4)
        text(ctx, "120 bars", W / 2, 260, 90, WHITE, alpha=a, scale=pop((t - 0.2) / 0.5))
        text(ctx, "sort themselves", W / 2, 370, 90, YELLOW, alpha=a, scale=pop((t - 0.4) / 0.5))
        caption(ctx, t, "Sound on", 0.8, 2.5, YELLOW)
    elif t < SORT_END:
        f = min(FRAMES_SORT - 1, int((t - SORT_START) * FPS))
        bars(ctx, states[f], hi=set(active[f]))
        text(ctx, "Merge sort", W / 2, 300, 72, WHITE)
        pct = int(100 * (f + 1) / FRAMES_SORT)
        text(ctx, f"{pct}%", W / 2, 1640, 64, MUTED)
    elif t < SWEEP_END:
        k = int((t - SORT_END) / (SWEEP_END - SORT_END) * N)
        bars(ctx, sorted(arr0), sweep=k)
        text(ctx, "Merge sort", W / 2, 300, 72, WHITE)
        text(ctx, "Sorted.", W / 2, 1640, 64, GREEN, alpha=ease((t - SORT_END - 1.0) / 0.4))
    else:
        bars(ctx, sorted(arr0), sweep=N, alpha=0.25)
        a = ease((t - SWEEP_END) / 0.4)
        text(ctx, "Which sort", W / 2, 760, 90, WHITE, alpha=a, scale=pop((t - SWEEP_END) / 0.5))
        text(ctx, "should I race next?", W / 2, 880, 80, TEAL, alpha=a, scale=pop((t - SWEEP_END - 0.2) / 0.5))
        caption(ctx, t, "Tell me in the comments", SWEEP_END + 0.6, DUR + 0.1, YELLOW)


def audio(path):
    n = int(SR * DUR)
    out = np.zeros(n)
    blip_len = int(0.09 * SR)
    tt = np.arange(blip_len) / SR
    envb = np.exp(-tt * 35) * np.minimum(1, tt * 400)

    def blip(at, v, gain=0.22):
        f = 200 + 900 * (v / N)
        s = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(4 * np.pi * f * tt)) * envb
        i = int(at * SR)
        j = min(n, i + blip_len)
        if i < n:
            out[i:j] += s[: j - i] * gain

    for f in range(FRAMES_SORT):
        st = states[f]
        for k in active[f][:2]:
            blip(SORT_START + f / FPS, st[k])
    for k in range(N):
        blip(SORT_END + k * (SWEEP_END - SORT_END) / N, k + 1, 0.18)
    # soft pad underneath
    t_all = np.arange(n) / SR
    pad = sum(np.sin(2 * np.pi * f * t_all) for f in (110, 164.81, 220, 277.18)) * 0.03
    pad *= np.clip(t_all / 1.5, 0, 1) * np.clip((DUR - t_all) / 2, 0, 1)
    mix = out + pad
    mix /= np.max(np.abs(mix)) / 0.85
    pcm = (np.stack([mix, mix], axis=1) * 32767).astype(np.int16)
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
