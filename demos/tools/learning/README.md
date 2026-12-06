# Learning with Emkay

`../../emkay-learning.mp4` (about 55 s, 1920×1080, English), made for Show and tell on the OVOS Matrix:
Emkay as a teacher – practice for school (maths, maps and flags, shapes, science), the music teacher,
the dance teacher, the exercise coach and the drawing teacher – teaching Emkay an answer yourself, and
learning to make a skill in Emkay Blocks. All coming to the Emkay store.

It is made by code, from the skills themselves (`stills.py`, into `shots/`):

- **The practice skills' quiz cards** – math-, geography-, geometry- and science-practice – are cut from
  their `docs/screens.svg`; the opening's *7 × 8* and *56 ✓* are drawn fresh with math-practice's own
  `board.py` and `screen.py`.
- **The music teacher's** keyboard (G major), chord chart (F) and tuner are drawn by its `screen.py`.
- **The dance teacher's** steps and **the exercise coach's** chair exercises are from their docs sheets,
  **the drawing teacher's** animals from ovos-skill-drawing's `docs/sheet-animals.svg`.
- **Emkay Blocks** is a screenshot of blocks.emkay.ai with the guided *Guess the number* example, where
  Emkay puts the blocks down one at a time and explains each of them.
- **Teaching Emkay** (ovos-skill-fallback-learn) is Emkay's face and what you say to him.
- **The icons** (`logos/`) are each skill's `icon.png`, and Emkay Blocks' `icon.svg`.
- **The music** is ovos-skill-jamband's swing on *The Entertainer* (drums, bass, piano, brass, sax) –
  glad and playful, and low under the voice.

`script.py` holds every line and what is on screen; `../film/build.py` puts it together.

## Making it

As `../games` (the skills' repos side by side in `$GAMES`). From `demos/tools`:

```bash
python learning/stills.py                       # the screens, into learning/shots/
python film/build.py learning --frames 6,20     # a few test stills in learning/build/
python film/build.py learning                   # the video
```

A few signs the fonts on the machine making it lack (●, ✓, ♯, superscripts) are swapped for plain ones
in `stills.py`; on a device the screens have their own fonts.
