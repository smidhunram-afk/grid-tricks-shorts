Samples for a possible second channel (on hold until after 14 Jan 2027).
- ink01_21_days.py: chosen direction. Psychology & habits, ink/hand-drawn style, max 1 minute. Needs the Caveat font (OFL, from npm @fontsource/caveat, converted to TTF).
- money01_5_a_day.py, satisfying01_sort.py (+ catchy_audio.py): other samples considered.
Run from the tools/ folder so gt_engine.py is importable (copy these next to gt_engine.py).
- char01_merged_cells.py + char01_narrated.py: talking-characters skit. The narrated version uses free offline voices: `apt-get update && apt-get install -y rhvoice rhvoice-english` (voices clb and bdl, pitched up for a cartoon sound), with lip-sync from the audio.

## Narration voices (Midhun's choice, use for any narrated content)
- Voice 2 = RHVoice `slt` (woman, US) and Voice 5 = RHVoice `bdl` (man, US).
- Always `RHVoice-test -q max -R 48000`, no pitch/speed tricks (they muffle the voice), then EQ:
  `highpass=f=80,equalizer=f=250:t=q:w=1.2:g=-4,equalizer=f=3200:t=q:w=1.0:g=4,treble=g=3:f=7000,acompressor=threshold=-20dB:ratio=3:attack=5:release=60`
- Install: `apt-get update && apt-get install -y rhvoice rhvoice-english`
- whatif01_moon.py: 'What if...?' sample. Star (voice 2) asks, owl (voice 5) explains; music ducks from 0.32 to 0.08 under narration; captions on screen.
