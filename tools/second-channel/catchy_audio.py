import sys, wave
import numpy as np
sys.argv = sys.argv[:1] + ["_unused"]
import satisfying01_sort as S

SR = 48000
DUR = S.DUR
BPM = 124
beat = 60 / BPM
six = beat / 4
n = int(SR * DUR)
t_all = np.arange(n) / SR
rng = np.random.default_rng(3)
mix = {k: np.zeros(n) for k in ("drums", "bass", "chords", "lead")}


def add(buf, at, sig, gain=1.0):
    i = int(at * SR)
    if i >= n or i < 0:
        return
    j = min(n, i + len(sig))
    mix[buf][i:j] += sig[: j - i] * gain


def tt(sec):
    return np.arange(int(sec * SR)) / SR


midi = lambda m: 440 * 2 ** ((m - 69) / 12)

# drums
kt = tt(0.35)
kick = np.sin(2 * np.pi * (45 + 110 * np.exp(-kt * 30)) * kt) * np.exp(-kt * 9)
cn = rng.standard_normal(int(0.18 * SR))
clap = np.diff(cn, prepend=0) * np.exp(-np.arange(len(cn)) / SR * 22)
hn = rng.standard_normal(int(0.04 * SR))
hat = np.diff(np.diff(hn, prepend=0), prepend=0) * np.exp(-np.arange(len(hn)) / SR * 90)
start_drums = S.SORT_START  # drop when the sort starts
nb = int(DUR / beat) + 1
for i in range(nb):
    at = i * beat
    if at < start_drums - 0.01:
        if at >= start_drums - 2 * beat:  # little build-up
            add("drums", at, clap, 0.25)
        continue
    add("drums", at, kick, 0.9)
    if i % 2 == 1:
        add("drums", at, clap, 0.45)
    add("drums", at + beat / 2, hat, 0.25)
    add("drums", at + beat / 4, hat, 0.08)
    add("drums", at + 3 * beat / 4, hat, 0.08)

# chords: Am F C G (one bar each), plucky saw-ish stabs on off-beats
prog = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]
bassn = [45, 41, 48, 43]
bar = beat * 4


def pluck(f, length, bright=6):
    x = tt(length)
    s = sum(np.sin(2 * np.pi * f * h * x) / h for h in range(1, bright))
    return s * np.exp(-x * 7) * np.minimum(1, x * 300)


for b in range(int(DUR / bar) + 1):
    c = prog[b % 4]
    for k in range(4):
        at = b * bar + k * beat + beat / 2
        for m in c:
            add("chords", at, pluck(midi(m + 12), 0.3), 0.05)
    for k in range(8):  # driving 8th-note bass
        at = b * bar + k * beat / 2
        x = tt(beat / 2)
        f = midi(bassn[b % 4] - 12)
        s = (np.sin(2 * np.pi * f * x) + 0.4 * np.sign(np.sin(2 * np.pi * f * x))) * np.exp(-x * 6)
        add("bass", at, s, 0.18 if at >= start_drums else 0.08)

# lead: sort moves -> A minor pentatonic notes, quantised to 16ths
scale = [57, 60, 62, 64, 67, 69, 72, 74, 76, 79, 81]
used = set()
for f in range(S.FRAMES_SORT):
    if not S.active[f]:
        continue
    at = S.SORT_START + f / S.FPS
    q = round(at / six) * six
    if q in used:
        continue
    used.add(q)
    v = S.states[f][S.active[f][0]]
    note = scale[min(len(scale) - 1, int(v / S.N * len(scale)))]
    add("lead", q, pluck(midi(note + 12), 0.22, 4), 0.11)
# final sweep: rising arpeggio across the scale, 16ths
sweep_steps = int((S.SWEEP_END - S.SORT_END) / six)
for k in range(sweep_steps):
    note = scale[k % len(scale)] + 12 * (k // len(scale))
    add("lead", S.SORT_END + k * six, pluck(midi(min(note, 96) + 12), 0.25, 4), 0.12)

# riser into the drop
rt = tt(S.SORT_START)
riser = rng.standard_normal(len(rt))
riser = np.convolve(riser, np.ones(8) / 8, mode="same") * (rt / rt[-1]) ** 2
add("drums", 0, riser, 0.12)

out = mix["drums"] + mix["bass"] + mix["chords"] + mix["lead"]
out *= np.clip(t_all / 0.3, 0, 1) * np.clip((DUR - t_all) / 1.5, 0, 1)
out = np.tanh(out * 1.2)
out /= np.max(np.abs(out)) / 0.9
pcm = (np.stack([out, out], axis=1) * 32767).astype(np.int16)
with wave.open("/home/claude/catchy.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("ok")
