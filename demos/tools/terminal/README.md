# Emkay Terminal

`../../emkay-terminal.mp4` (about 75 s, 1920×1080, English), made for Show and tell on the OVOS Matrix:
a look under Emkay's hood. *Hey Emkay – can I look under your hood? – Of course. How deep do you want to
go?* Emkay is OpenVoiceOS wrapped up and made easy, but it's all still there: from blocks (Emkay Blocks),
to code (Emkay Code), to a real terminal (Emkay Terminal) – nothing to install, no account, all in the
browser.

It is made by code (`stills.py`, into `shots/`):

- **Every terminal picture is emkay-terminal itself** (0.1.0a19 or newer): its own Session on the made-up
  Emkay that the manual's pictures use (`emkay_terminal.docs.DemoHost`), keys typed one by one, the
  screen read with pyte and drawn as a window. `man ls`; nano on the hello skill's dialog and the skill
  answering with the new words; `xray` and `xray why`; nano catching a missing comma in mycroft.conf and
  showing it as YAML; `emkay debug`. The made-up Emkay answers from `ANSWERS` in `stills.py`, and xray's
  clock steps as on a real Emkay.
- **Emkay Blocks** is the guided example from `../learning/shots/blocks-2.png`, **Emkay Code** is
  dev.emkay.ai's `img/code/7-answer.webp` (VS Code with Emkay answering next to the skill).
- **The icons** (`logos/`) are the manual's `blocks.png`, `code.png` and `terminal.png`.
- **The music** is ovos-skill-jamband's blues on *In the Hall of the Mountain King* (drums, bass, piano,
  organ) – sly and easy, low under the voice.

`script.py` holds every line and what is on screen; `../film/build.py` puts it together.

## Making it

As `../home-brands`. From `demos/tools`:

```bash
pip install "emkay-terminal[docs]"               # pyte, for the screens
python terminal/stills.py                         # the screens, into terminal/shots/
python film/build.py terminal --frames 6,20       # a few test stills in terminal/build/
python film/build.py terminal                     # the video
```

`film/build.py` keeps the parts it has made (`terminal/build/p*.mp4`): delete them after changing
`script.py` or the pictures, or the old pictures end up under the new words.
