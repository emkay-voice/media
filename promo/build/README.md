# Building the Emkay promo video

The promo videos (`../emkay-promo-da.mp4`, `../emkay-promo-en.mp4`) are made by code: Emkay's own Piper voice
reads a script, a small funk jam is written as MIDI and played with FluidSynth, and the pictures are screenshots
of emkay.ai, the store, Emkay Dev and Emkay itself, with slow zooms, subtitles and the Emkay face.

The face is a Python port of the [ovos-visage](https://github.com/OscillateLabsLLC/ovos-visage) face
(`static/face/face.js` and `visemes.js`, Apache-2.0): the same ring eyes, blinks and squints, and the same
seven mouth shapes. The mouth shape is picked from how loud and how bright the voice is at each moment
(not from real phonemes), so it moves with the speech but not word for word.

## What you need

- Python 3 with `piper-tts mido numpy soundfile pillow playwright`, and Chrome or Chromium for Playwright
- `ffmpeg`, `fluidsynth` and the FluidR3 GM soundfont (`/usr/share/sounds/sf2/FluidR3_GM.sf2`)
- the Inter font (`/usr/share/fonts/opentype/inter/`)
- Piper voices in `voices/`: `da_DK-talesyntese-medium.onnx` and `en_GB-alan-low.onnx` (with their `.json`),
  from [rhasspy/piper-voices](https://huggingface.co/rhasspy/piper-voices)

## Steps

```bash
# 1. screenshots (Danish and English); the scripts write clips2/, full/, shots/ and the _en folders
python3 shoot_sections_da.py && python3 shoot_pages_da.py
python3 shoot_app_start_da.py && python3 shoot_app_clock.py
python3 shoot_sections_en.py && python3 shoot_pages_en.py && python3 shoot_app_start_en.py

# 2. the video: emkay-promo-da.mp4 / emkay-promo-en.mp4
python3 build.py da
python3 build.py en

# a few test stills (seconds) instead of the whole video
python3 build.py da --frames 3,45,120
```

## The script

`script_da.py` and `script_en.py` hold every line Emkay says, what is on screen while he says it, the speech
bubbles for what you say to him and the music cues of the opening jam (drums, slower, bass, piano). `tts()` in
each file respells words for the voice, e.g. "Em kæi" for Emkay and "Hai" for Hey in Danish. A new language
is a new `script_<lang>.py`, a Piper voice and screenshots in that language; the hard part is the
pronunciation, which someone who speaks the language should listen to.

The music is a MIDI jam made for the video, not a recording of ovos-skill-jamband.
