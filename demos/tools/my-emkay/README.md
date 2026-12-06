# My Emkay – all your Emkays, one assistant

`../../emkay-my-emkay.mp4` (about 50 s, 1920×1080, English), made for Show and tell on the OVOS Matrix:
your Emkays synced, not connected (ovos-PHAL-plugin-sync) – a workout counted across devices, adding one
with a QR code, what is shared and what each keeps, my.emkay.ai, an answer taught on one and known by all,
and sealed with a secret only your devices know.

- **my.emkay.ai** (`shots/my-*.png`) is the real page (emkay-voice/my's `site/`), served locally with a
  few lines added to `js/app.js` that give it a demo group of three devices – *Bedroom tablet*, *My phone*,
  *Work PC* – instead of logging in. The QR code is of a demo code that joins nothing. Those lines are only
  in the copy used for the screenshots, never in the site.
- **The exercise coach's figures** come from `../learning/shots/exercise-chair.png`.
- **The icons** (`logos/`) are the manual's; `logos/my-big.png` is my.emkay.ai's `icon.svg`.
- **The music** is ovos-skill-jamband's pop on *Daisy Bell* – warm, and the song a computer sang first.

`script.py` holds every line and what is on screen; `../film/build.py` puts it together.

```bash
python film/build.py my-emkay --frames 5,20    # from demos/tools: a few test stills
python film/build.py my-emkay                  # the video
```
