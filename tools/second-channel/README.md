Samples for a possible second channel (on hold until after 14 Jan 2027).
- ink01_21_days.py: chosen direction. Psychology & habits, ink/hand-drawn style, max 1 minute. Needs the Caveat font (OFL, from npm @fontsource/caveat, converted to TTF).
- money01_5_a_day.py, satisfying01_sort.py (+ catchy_audio.py): other samples considered.
Run from the tools/ folder so gt_engine.py is importable (copy these next to gt_engine.py).
- char01_merged_cells.py + char01_narrated.py: talking-characters skit. The narrated version uses free offline voices: `apt-get update && apt-get install -y rhvoice rhvoice-english` (voices clb and bdl, pitched up for a cartoon sound), with lip-sync from the audio.

## Narration voices (Midhun's choice, use for any narrated content)
- Voice 2 = RHVoice `slt` (woman, US) and Voice 5 = RHVoice `bdl` (man, US).
- Always `RHVoice-test -q max -R 48000`, no pitch/speed tricks (they muffle the voice), then EQ:
  `highpass=f=110,equalizer=f=300:t=q:w=1.5:g=-6,equalizer=f=2800:t=q:w=1.2:g=4,equalizer=f=5000:t=q:w=1.5:g=5,aexciter=amount=2:drive=4:blend=0:freq=4500:ceil=16000,treble=g=4:f=9000,deesser=i=0.4,acompressor=threshold=-22dB:ratio=3.5:attack=3:release=50` (clearer chain, 15 Dec)
- Under narration, duck music to about 0.05 of full scale (0.32 between lines).
- Install: `apt-get update && apt-get install -y rhvoice rhvoice-english`
- whatif01_moon.py: 'What if...?' sample. Star (voice 2) asks, owl (voice 5) explains; music ducks from 0.32 to 0.08 under narration; captions on screen.
- story01_inspector.py: 'Tiny good deeds' toon story (original deadpan characters, cel-shaded look, no narration, SFX + own track).
