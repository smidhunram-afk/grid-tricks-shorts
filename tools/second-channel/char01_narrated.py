"""Talking-characters Short with real narration (offline RHVoice), lip-sync from the audio."""
import sys, subprocess, wave, os
import numpy as np
import char01_merged_cells as C
from gt_engine import SR, render, mux, make_music

VOICES = {"sheet": "slt", "calc": "bdl"}  # Midhun's picks: voice 2 (woman, US) and voice 5 (man, US)
EQ = "highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-4,equalizer=f=3200:t=q:w=1.0:g=4,treble=g=3:f=7000,acompressor=threshold=-20dB:ratio=3:attack=5:release=60"
SCRIPT = [
    ("calc", "Why do you look so stressed?"),
    ("sheet", "Someone merged cells. Again."),
    ("calc", "Monsters."),
    ("sheet", "Then they typed the totals in. By hand."),
    ("calc", "Not. The. Totals."),
    ("sheet", "Tag the person who did this."),
]
TMP = "/tmp/char_tts"
os.makedirs(TMP, exist_ok=True)


def tts(i, who, line):
    voice = VOICES[who]
    raw, out = f"{TMP}/{i}_raw.wav", f"{TMP}/{i}.wav"
    subprocess.run(["RHVoice-test", "-p", voice, "-q", "max", "-R", "48000", "-o", raw], input=line.encode(),
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # full quality, no pitch tricks (they muffle it); light EQ for clarity
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af", f"aresample=48000,{EQ}",
                    "-ar", "48000", "-ac", "1", out], check=True)
    with wave.open(out) as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    # trim silence
    idx = np.where(np.abs(data) > 0.02)[0]
    return data[max(0, idx[0] - 800): idx[-1] + 2400] if len(idx) else data


clips, lines, t = [], [], 2.4
for i, (who, line) in enumerate(SCRIPT):
    d = tts(i, who, line)
    dur = len(d) / SR
    if i == 5:  # after the faint
        t += 1.6
    lines.append((who, t, t + dur + 0.35, line))
    clips.append((t, d))
    t += dur + 0.45
FAINT_AT = lines[4][2] - 0.1
DUR = round(t + 3.8, 1)

# loudness envelope per line for lip-sync (20 ms windows)
ENV = []
for (st, d) in clips:
    win = int(0.02 * SR)
    n = len(d) // win
    e = np.sqrt((d[: n * win].reshape(n, win) ** 2).mean(axis=1))
    ENV.append((st, e / (e.max() + 1e-6)))


def mouth_open(t, speaking):
    if not speaking:
        return 0.0
    for (st, e), (who, s, end, line) in zip(ENV, lines):
        if s <= t < end:
            k = int((t - st) / 0.02)
            if 0 <= k < len(e):
                return float(np.clip(e[k] * 1.3, 0, 1))
            return 0.0
    return 0.0


def talking(who, t):
    for (w_, s, e, line) in lines:
        if w_ == who and s <= t < e:
            return True, line
    return False, None


C.LINES, C.FAINT_AT, C.DUR = lines, FAINT_AT, DUR
C.mouth_open, C.talking = mouth_open, talking


def audio(path):
    n = int(SR * DUR)
    voice = np.zeros(n)
    for st, d in clips:
        i = int(st * SR)
        voice[i:i + len(d)] += d[: max(0, n - i)] * 0.95
    L = int(0.6 * SR)
    x = np.arange(L) / SR
    f = 900 * np.exp(-x * 2.2)
    slide = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 2)
    i = int(FAINT_AT * SR)
    voice[i:i + L] += slide[: max(0, n - i)] * 0.25
    music = make_music(DUR, 4) * 0.22  # quieter under speech
    mix = voice + music
    mix /= np.max(np.abs(mix)) / 0.9
    pcm = (np.stack([mix, mix], 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    out = sys.argv[1]
    print("duration", DUR, [(w, round(s, 2), round(e, 2)) for w, s, e, _ in lines])
    if len(sys.argv) > 2:
        render(C.frame, DUR, out, [float(x) for x in sys.argv[2:]])
    else:
        render(C.frame, DUR, out + "_v.mp4")
        audio(out + ".wav")
        mux(out + "_v.mp4", out + ".wav", out + ".mp4")
