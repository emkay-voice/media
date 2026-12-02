# Building the exercise coach video

`../../emkay-exercise-coach.mp4` shows [ovos-skill-exercise-coach](https://github.com/emkay-voice/ovos-skill-exercise-coach)
with [ovos-skill-jamband](https://github.com/emkay-voice/ovos-skill-jamband) playing along on
[ovos-phal-plugin-midi](https://github.com/emkay-voice/ovos-phal-plugin-midi). It is made by code, and
everything in it is the real thing, made offline:

- the pictures are the coach's own frames: `still()` and `overlay()` from the skill, which draw what it
  sends to the screen (the figure, the step, the seconds left and the bar)
- the music is the events jamband sends for the coach's background music (`band.py` sets it up as
  `ovos.jamband.background.start` does: the style, the parts in order, a tune, the intro in which the band
  builds up) and plays them with the MIDI plugin's own built-in synth, sample by sample
- the voice is Alan (`en_GB-alan-low`, Emkay's English voice) saying the coach's own English lines
- the timing follows the coach: the intro is long enough to name the music and count "three, two, one"
  in the exercise's own time, "now!" comes on the first bar with the whole band, the figure waits in
  its starting position until then and goes back to it after the last one, the band ends on a chord

So the movements and the beats line up exactly. The figure is drawn at 30 frames a second here; on a
device the coach sends four frames a second.

The face is the promo's port of the ovos-visage face (`../../../promo/build/visage.py`).

## What you need

- Python 3 with `ovos-skill-exercise-coach ovos-skill-jamband ovos-phal-plugin-midi piper-tts cairosvg
  soundfile numpy pillow`
- `ffmpeg`, the Inter font (`/usr/share/fonts/opentype/inter/`) and DejaVu Sans (for the ♪)
- the Piper voice `en_GB-alan-low.onnx` (with its `.json`) in `voices/`, from
  [rhasspy/piper-voices](https://huggingface.co/rhasspy/piper-voices)

## Steps

```bash
python3 coach_video.py                      # emkay-exercise-coach.mp4
python3 coach_video.py --frames 6,45,90     # a few test stills (seconds) in build/
```

The script (what Emkay says, which exercises, music and tunes) is `opening()`, `timeline()` and
`ending()` in `coach_video.py`.
