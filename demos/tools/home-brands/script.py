"""Emkay Home – every brand, one home. About 45 seconds, for Show and tell on the OVOS Matrix.

Every line Emkay says, what is on screen while he says it, and what "you" say to him (a speech bubble).
The pictures are the real thing: the control panel of a house (Emkay Home's own branding) with a
real openHAB 4.3 connected on it, the manual and emkay.ai/home – see README.md.

A shot is ("img", file, (x, y, w) from, (x, y, w) to) – a slow zoom over the picture, as fractions of
it – or ("face", {...}), ("card", {...}) or ("logos", {...}). "reveal" shows the first n brand logos;
"after" swaps to a second picture `cut` seconds into the line.
"""

S = "shots/"
YOU = "You"
FINAL = "emkay-home-brands.mp4"
MUSIC = ("bossa", ["drums", "bass", "guitar"], "scarborough_fair")     # low and steady under the voice
LOGO = "logos/emkay-home.png"

# the brands, in the order Emkay names them
LOGOS = [("dirigera", "IKEA DIRIGERA"), ("hue", "Philips Hue"), ("shelly", "Shelly"),
         ("openhab", "openHAB"), ("homey", "Homey Pro"), ("hubitat", "Hubitat"),
         ("zigbee2mqtt", "Zigbee2MQTT"), ("ihc", "LK IHC"), ("homeassistant", "Home Assistant")]

ITEMS = [
    # 1 – the hook: a lamp in a real house goes off
    dict(t=None, dur=2.6, shot=("face", {}), cap="Hey Emkay – turn off the light in the kitchen.", listen=True, pre=0.3),
    dict(t="Done.", shot=("img", S + "v7-kitchen-on.jpg", (0.14, 0.27, 0.45), (0.14, 0.27, 0.45)), cut=0.6,
         after=("img", S + "v8-kitchen-off.jpg", (0.14, 0.27, 0.45), (0.15, 0.28, 0.43)), gap=0.9),

    # 2 – the title
    dict(t=None, dur=2.2, shot=("card", dict(logo=True, title="Emkay Home", sub=["Every brand. One home. All in the house."]))),

    # 3 – the brands
    dict(t="Emkay Home brings your smart home together.", shot=("logos", {}), reveal=0, gap=0.2),
    dict(t="IKEA, Hue and Shelly.", reveal=3, gap=0.15),
    dict(t="openHAB, Homey and Hubitat.", reveal=6, gap=0.15),
    dict(t="Zigbee2MQTT and LK IHC.", reveal=8, gap=0.15),
    dict(t="And Home Assistant.", reveal=9, gap=0.6),

    # 4 – connecting your own
    dict(t="Every brand comes with the house.", shot=("img", S + "v1-brands-before.jpg", (0.135, 0.06, 0.5), (0.14, 0.1, 0.44)), gap=0.3),
    dict(t="Pick yours, type its address, connect.", shot=("img", S + "v3-form-filled.jpg", (0.135, 0.22, 0.5), (0.14, 0.3, 0.44)), gap=0.3),
    dict(t="No config files, and nothing leaves your network.", shot=("img", S + "v5-brands-after.jpg", (0.13, 0.04, 0.6), (0.14, 0.05, 0.52)),
         cut=1.6, after=("img", S + "v6-devices.jpg", (0.13, 0.12, 0.62), (0.14, 0.25, 0.56)), gap=0.6),

    # 5 – sharing with the Emkays in the house
    dict(t="And every Emkay in the house can borrow it, while still thinking for itself.",
         shot=("img", S + "v11-manual-lending.jpg", (0.33, 0.33, 0.48), (0.35, 0.35, 0.42)), gap=0.5),

    # 6 – OpenVoiceOS all the way
    dict(t="Pure OpenVoiceOS: one plugin per brand.",
         shot=("img", S + "v9-manual-brands.jpg", (0.34, 0.02, 0.5), (0.34, 0.3, 0.5)), gap=0.5),

    # 7 – the end
    dict(t="Emkay Home. emkay.ai slash home.", shot=("face", dict(url="emkay.ai/home", cy=400, scale=1.2)), gap=0.3),
    dict(t=None, dur=3.2, end=True, shot=("card", dict(logo=True, title="Emkay Home",
         sub=["emkay.ai/home · emkay.ai/manual", "github.com/emkay-voice · Built on OpenVoiceOS"]))),
]


def tts(text):
    """Spelling for Alan (en_GB)."""
    rep = [("emkay.ai", "emkay dot A I"), ("OpenVoiceOS", "Open Voice O S"), ("openHAB", "open hab"),
           ("Zigbee2MQTT", "Zigbee to M Q T T"), ("IHC", "I H C"), ("IKEA", "Ikea")]
    for a, b in rep:
        text = text.replace(a, b)
    return text
