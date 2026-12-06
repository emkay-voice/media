"""Emkay Home – the house lends a hand. About 50 seconds, for Show and tell on the OVOS Matrix.

Emkay Home is the house's own OpenVoiceOS: it ties the house's devices together and lends the Emkays what a
browser can't do – the home, its music and speakers, the family calendar and lists, a big model – while the
thinking stays on each Emkay (ovos-PHAL-plugin-peers, manual chapters 7 and 8). Pictures: the test house's
control panel from ../home-brands, emkay.ai/home, the manual's lending diagram, Emkay's face and the
manual's icons. Built with ../film/build.py.
"""

S = "shots/"
B = "../home-brands/shots/"
YOU = "You"
FINAL = "emkay-house.mp4"
MUSIC = ("reggae", ["drums", "bass", "guitar", "organ"], "oh_susanna")   # easy, homely
LEVEL = 0.26
LOGO = "logos/emkay-home-big.png"
COLS = 7
ICONS_ONLY = True

LOGOS = [(g, g) for g in [
    "emkay-home", "emkay-home-bootable", "ovos-PHAL-plugin-peers", "ovos-PHAL-plugin-home", "ovos-skill-home",
    "ovos-PHAL-plugin-media-lender", "ovos-media-provider-peer", "ovos-PHAL-plugin-media-output",
    "ovos-media-output-plugin-cast", "ovos-media-output-plugin-snapcast", "ovos-PHAL-plugin-calendar",
    "ovos-skill-calendar", "ovos-skill-lists", "ovos-skill-schedule", "ovos-peer-persona-plugin",
    "ovos-skill-intercom", "ovos-skill-network-scanner", "ovos-network-log", "ovos-skill-guardian"]]


def img(path, a=(0.0, 0.0, 1.0), b=(0.03, 0.03, 0.94)):
    return ("img", path, a, b)


def face(where, **o):
    return dict(shot=("face", o), tag=where)


ITEMS = [
    # 1 – the hook: a tablet that is only a browser turns off a real lamp
    dict(t=None, dur=2.6, cap="Hey Emkay – turn off the light in the kitchen.", listen=True, pre=0.3,
         **face("Bedroom tablet")),
    dict(t="Done.", shot=img(B + "v7-kitchen-on.jpg", (0.14, 0.27, 0.45), (0.14, 0.27, 0.45)), cut=0.6,
         after=img(B + "v8-kitchen-off.jpg", (0.14, 0.27, 0.45), (0.15, 0.28, 0.43)), gap=0.6),
    dict(t="The house lends me its lights.", gap=0.5, **face("Bedroom tablet")),

    # 2 – the title
    dict(t=None, dur=2.0, shot=("card", dict(logo=True, title="Emkay Home",
                                            sub=["The house's own OpenVoiceOS."]))),

    # 3 – getting it
    dict(t="One line on a Pi or an old PC –",
         shot=("card", dict(title="Get Emkay Home", code="curl -fsSL https://emkay.ai/home.sh | bash")), gap=0.15),
    dict(t="or an image, or a Home Assistant app.",
         shot=img(S + "home-get.png", (0.0, 0.25, 1.0), (0.0, 0.35, 0.9)), gap=0.4),

    # 4 – the home
    dict(t="Every brand in the house, in one home.",
         shot=img(B + "v6-devices.jpg", (0.13, 0.12, 0.62), (0.14, 0.25, 0.56)), gap=0.4),

    # 5 – lending
    dict(t="It lends the Emkays what a browser can't – each still thinks for itself.",
         shot=img(S + "lending.png", (0.0, 0.0, 1.0), (0.04, 0.06, 0.92)), gap=0.4),

    # 6 – three things you can ask any Emkay in the house
    dict(t=None, dur=2.0, cap="Play some jazz in the living room.", listen=True, **face("Kitchen")),
    dict(t="Playing on the living room speaker.", gap=0.3),
    dict(t=None, dur=1.8, cap="What are we doing today?", listen=True, **face("My phone")),
    dict(t="The dentist at ten – and family football at five.", gap=0.3),
    dict(t=None, dur=1.9, cap="Put milk on the shopping list.", listen=True, **face("Bedroom tablet")),
    dict(t="Milk is on the family's list.", gap=0.4),

    # 7 – the house's assistant
    dict(t="When I don't know, I can ask the house's big model – if you allow it.", gap=0.4,
         **face("Kitchen")),

    # 8 – it stays in the house
    dict(t="It stays on your own network – never what was heard.",
         shot=("card", dict(title="Stays in the house", sub=["On your own network only · encrypted",
                                                             "Never what was heard · Guardian shows what crossed"])),
         gap=0.4),

    # 9 – the parts, and the end
    dict(t="Emkay Home: the house lends a hand.", shot=("logos", {}), reveal=len(LOGOS), gap=0.5),
    dict(t="emkay.ai slash home.", shot=("face", dict(url="emkay.ai/home", cy=400, scale=1.2)), gap=0.3),
    dict(t=None, dur=3.2, end=True, shot=("card", dict(logo=True, title="Emkay Home",
         sub=["emkay.ai/home · emkay.ai/manual", "github.com/emkay-voice · Built on OpenVoiceOS"]))),
]


def tts(text):
    """Spelling for Alan (en_GB)."""
    rep = [("emkay.ai", "emkay dot A I"), ("OpenVoiceOS", "Open Voice O S")]
    for a, b in rep:
        text = text.replace(a, b)
    return text
