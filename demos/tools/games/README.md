# Games with Emkay

`../../emkay-games.mp4` (about 50 s, 1920×1080, English), made for Show and tell on the OVOS Matrix:
every game you play with Emkay – Ludo, Yatzy, Kalaha, chess, mill, checkers, backgammon, reversi, four in
a row, snakes and ladders, Code Breaker, draw and guess and the quiz – the adventures, Pixman and Star
Patrol, all coming to the Emkay store.

It is made by code, from the games themselves:

- **The screens** (`shots/`) are the games' own. `stills.py` loads each skill's `engine.py` and
  `picture.py` (never its OVOS `__init__`), plays a few moves – Dad, Anna and Emkay in Ludo, a few lines
  on both Yatzy sheets, a few moves of each board game against Emkay, Pixman and Star Patrol played by
  their own test bots until there is something to see – and renders the 800×500 SVG at 1920 wide.
- **The adventures** are drawn by ovos-skill-adventure's `picture.py` from the plugins' own pictures:
  the throne room of *Emkay's Quest* with the old king and Klodshans, the crown prince, beside him
  (moved there for the picture), the workshop of *Emkay in Space* with the little Emkay robot and the
  ship's red lamp speaking, the diver at the *Sunken Ship*, the mummy of *The Night Watch*, the dragon
  of *The Dragon's Egg* and the egg of *The Hatchery*.
- **The store's front** at the end is every game's icon – 24 of them.
- **Draw and guess** and **the quiz** are cut from the skills' `docs/screens.svg`.
- **The icons** (`logos/`) are each game's `icon.png`; `logos/emkay.png` is emkay.ai's.
- **Emkay's voice** is Piper's `en_GB-alan-low`, the face the promo's port of ovos-visage.
- **The music** is ovos-skill-jamband's disco on *Korobeiniki* (drums, bass, guitar, strings) – a bit
  more go in it than the Home film's bossa, and just as low under the voice.

`script.py` holds every line and what is on screen; `../film/build.py` puts it together.

## Making it

The same as `../home-brands` (Python with piper-tts, numpy, soundfile, pillow, cairosvg, the jam band and
the MIDI synth; `$FFMPEG`, `$FONTS`, `$VOICES`), and the games' repos checked out side by side in `$GAMES`
(default `~/WORK/.video-games/repos`). From `demos/tools`:

```bash
python games/stills.py                       # the screens, into games/shots/
python film/build.py games --frames 6,22     # a few test stills in games/build/
python film/build.py games                   # the video
```
