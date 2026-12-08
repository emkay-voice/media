# Building Emkay's shorts

The shorts (`../emkay-<name>-<lang>.mp4`, 1080×1920) are made for TikTok, YouTube Shorts and Instagram
Reels: each one shows one thing Emkay can do, in 15–50 seconds. They are made by code, and what they show
is the real thing:

- **The real Emkay, recorded in a phone-sized window.** `record.py` starts app.emkay.ai in headless Chrome
  (412×732, 9:16), says the sentences in `takes.py` to it the way the keyboard does, and records the screen
  as a screencast (about 24 frames a second) and the bus (what was asked, what Emkay said and when). Danish
  is recorded through Emkay Dev's `?dev&lang=da-DK`, which boots Emkay in that language.
- **Web pages** (emkay.ai, the store, Emkay Home, Emkay Dev) recorded the same way by `web.py`.
- **The demo videos** in `../../demos/` for Emkay singing, the jam band, Emkay Blocks and Emkay Code –
  the singing and the band with their own sound.
- **Emkay's voice** is Piper with Emkay's own voices (`en_GB-alan-low`, `da_DK-talesyntese-medium` and the
  other languages' for the languages short). What Emkay answers in a recording is said in his voice at the
  moment he said it, so the words are his. The Danish voice gets a few words respelled (`SPOKEN` in
  `build.py`), as in the promo.
- **The face** is the promo's port of ovos-visage (`visage.py`), its mouth moving with the voice.
- **The jam band short** plays what the band really played in the recording: `record.py` keeps the
  `ovos.midi.events` the jam band sent (and its `ovos.midi.cancel`s), and `build.py` plays them again
  at the times they were meant for with ovos-phal-plugin-midi's own synth – so the sound matches the
  chords on the screen.
- **The music** underneath the other shorts is ovos-skill-jamband, played offline by ovos-phal-plugin-midi's synth
  (`band.py`, from the exercise coach video), ducked while Emkay talks.

`shorts.py` says what each short shows and says, in English and Danish; `build.py` puts it together with
big captions, the question asked in a speech bubble, and the same ending: Emkay's face and emkay.ai.

## What you need

- Python 3 with `playwright piper-tts numpy soundfile pillow`, and
  `ovos-skill-jamband ovos-phal-plugin-midi` from GitHub (main)
- Chrome (`/usr/bin/google-chrome`), `ffmpeg`, the Inter font (`/usr/share/fonts/opentype/inter/`)
- the Piper voices in `voices/` (`<voice>.onnx` and `.onnx.json`, from
  [rhasspy/piper-voices](https://huggingface.co/rhasspy/piper-voices)): the ones named in `build.py` and in
  the languages short

## Steps

```bash
python record.py en-US            # the recordings of the real Emkay (takes/en-US/…), ~15 minutes
python record.py da-DK
python web.py en-US && python web.py da-DK
python build.py en                # all shorts in English; or: python build.py da coach
python build.py da coach --frames 2,8,15   # a few test stills in cache/
```

`takes/`, `cache/` and `voices/` are not in the repository. A recording can come out differently from
time to time (Emkay's answers are live: a fact service may not answer, a quiz asks another flag), so look
at the takes before building – `from`/`to` in `shorts.py` point into them by step and seconds.

## The teachers short

`emkay-teachers-<lang>.mp4` shows Emkay's teachers (maths, reading, languages, coding, copyright, religion,
children's rights, the brain and AI), recorded from their own demos on the real Emkay. It has its own code:
`teach_record.py` installs the teachers and records the takes in `teach_takes.py` (`--en` for English),
and `teach_short.py da|en` puts the short together with `build.py`'s Short. Its music is `teach_band.py`:
the jam band built up the way the teachers teach – the piano alone ("I show you"), drums and bass joining
("we do it together"), the whole band with a glockenspiel on the tune ("now you try") – ending on one
chord under the end card.
