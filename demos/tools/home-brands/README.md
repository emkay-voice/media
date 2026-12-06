# Emkay Home – every brand, one home

`../../emkay-home-brands.mp4` (about 45 s, 1920×1080, English), made for Show and tell on the OVOS Matrix:
the brands Emkay Home can use, how one is connected, and how the house lends its home to the Emkays in it.

It is made by code, from the real thing:

- **The house's control panel** with Emkay Home's own branding (`emkay-home/panel/system.conf`), its page
  *Home* from ovos-PHAL-plugin-home 0.2, all nine brands installed – and a **real openHAB 4.3** in a container
  (rooms, lamps, a blind, a radiator, a window). The kitchen light going off is the panel's own on/off
  button, and openHAB really turned it off; openHAB is connected with the form *Connect a brand*. Homey,
  Hubitat and IHC are only shown as logos and in the form's list – never as connected.
- **The manual** (emkay.ai/manual): chapter 8's lending diagram and chapter 9's table of brands.
- **The brands' logos** (`logos/`, as in each brand plugin's repo, from Home Assistant's brands and
  zigbee2mqtt.io) – their owners' trademarks, shown only to say what Emkay Home works with.
- **Emkay's voice** is Piper's `en_GB-alan-low`, Emkay's English voice; the face is the promo's port of
  ovos-visage (`../../../promo/build/visage.py`), its mouth moving with the voice.
- **The music** is ovos-skill-jamband's bossa on *Scarborough Fair* (drums, bass, guitar, four bars to
  build up), played offline by ovos-phal-plugin-midi's synth through the shorts' `band.py` – real
  background music: low, and not ducked while Emkay talks.

`script.py` holds every line, what is on screen while it is said and the speech bubble;
`../film/build.py` puts it together (the same builder makes `../games`).

## What you need

- Python 3 with `piper-tts numpy soundfile pillow`, and `ovos-skill-jamband ovos-phal-plugin-midi` from GitHub
- an `ffmpeg` with libx264 (`$FFMPEG`; e.g. the one in `imageio-ffmpeg`), the Inter fonts (`$FONTS`) and
  Piper's `en_GB-alan-low` (`.onnx` and `.onnx.json`) in `$VOICES`

From `demos/tools`:

```bash
python film/build.py home-brands --frames 2,10,20    # a few test stills in home-brands/build/
python film/build.py home-brands                     # the video
```

`build/` is not in the repository. A part of the pictures already made is kept: delete `build/p*.mp4`
after changing the pictures or the script.

## The screenshots

`shots/` were taken at 1920×1080 with Playwright: the control panel (`ovos-control-panel`, its language
set to English, with Emkay Home's `system.conf` as `MYCROFT_SYSTEM_CONFIG`) on a test bus, with
ovos-PHAL-plugin-home and the brands installed and openHAB 4.3 in podman; the manual's `site/` and
emkay.ai served locally. To take them again, set the house up the same way and scroll to the same places:
*Brands* before and after, *Connect a brand* filled in, the devices (all, and the kitchen before and after
its light is turned off), and the manual's chapters 8 and 9.
