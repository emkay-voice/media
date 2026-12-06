# Emkay Home – the house lends a hand

`../../emkay-house.mp4` (about 55 s, 1920×1080, English), made for Show and tell on the OVOS Matrix:
Emkay Home as the house's own OpenVoiceOS – a bedroom tablet that is only a browser turning off a real
lamp the house lends it, getting Emkay Home, every brand in one home, and what the house lends the Emkays
(ovos-PHAL-plugin-peers): music on the house's speakers, the family calendar and lists, a big model when
you allow it – on the house's own network, never what was heard.

- **The control panel** pictures (the kitchen light on and off, the devices) are the test house's from
  `../home-brands/shots/` – a real openHAB 4.3 connected in Emkay Home's control panel.
- **emkay.ai/home** (`shots/home-*.png`) is a screenshot of the page; `shots/lending.png` is the manual's
  `images/diagrams/lending.svg`.
- **The dialogs** (music, calendar, list, the house's assistant) are Emkay's face and what you say, each at
  a device of the house (the label at the top left). They say what manual chapter 8 says the house lends.
- **The icons** (`logos/`) are the manual's; `logos/emkay-home-big.png` is Emkay Home's logo.
- **The music** is ovos-skill-jamband's reggae on *Oh! Susanna* – easy and homely.

`script.py` holds every line and what is on screen; `../film/build.py` puts it together.

```bash
python film/build.py house --frames 5,20    # from demos/tools: a few test stills
python film/build.py house                  # the video
```
