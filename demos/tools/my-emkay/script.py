"""My Emkay – all your Emkays, one assistant. About 45 seconds, for Show and tell on the OVOS Matrix.

Your Emkays are synced, not connected (ovos-PHAL-plugin-sync): settings, what skills remember and the
library of skills follow you; each device keeps its own voice and microphone. Pictures: the exercise
coach's figures, my.emkay.ai (with three devices of a demo group, drawn by the real page – see README.md),
Emkay's face and the manual's icons. Built with ../film/build.py.
"""

S = "shots/"
YOU = "You"
FINAL = "emkay-my-emkay.mp4"
MUSIC = ("pop", ["drums", "bass", "piano", "guitar", "strings"], "daisy_bell")   # warm, glad – and the song a computer sang first
LEVEL = 0.24
LOGO = "logos/my-big.png"
COLS = 5
ICONS_ONLY = True

LOGOS = [(g, g) for g in [
    "ovos-PHAL-plugin-sync", "my", "ovos-skill-my-devices", "ovos-calendar-plugin-sync", "ovos-skill-lists",
    "ovos-skill-exercise-coach", "ovos-skill-fallback-learn", "blocks", "code", "emkay"]]


def img(path, a=(0.0, 0.0, 1.0), b=(0.03, 0.03, 0.94)):
    return ("img", path, a, b)


ITEMS = [
    # 1 – the hook: workouts in the bedroom in the morning, one more at work
    dict(t="Well done – that's three workouts this morning.", tag="Bedroom tablet", pre=0.3,
         shot=img("../learning/shots/exercise-chair.png"), gap=0.5),
    dict(t=None, dur=2.3, shot=("face", {}), tag="Work PC", cap="Hey Emkay – let's do a workout!", listen=True),
    dict(t="Sure! That's number four today.", gap=0.5),

    # 2 – the title
    dict(t=None, dur=2.0, shot=("card", dict(logo=True, title="My Emkay",
                                            sub=["All your Emkays, one assistant."]))),

    # 3 – synced, not connected
    dict(t="Your Emkays are synced, not connected – together they are one.",
         shot=img(S + "my-devices.png", (0.0, 0.0, 1.0), (0.0, 0.08, 0.6)), gap=0.3),
    dict(t="Add one with a QR code – scan it, and it joins.",
         shot=img(S + "my-add.png", (0.0, 0.0, 0.85), (0.0, 0.04, 0.62)), gap=0.3),

    # 4 – what comes along, and what doesn't
    dict(t="Your settings, your skills and what they remember come along.",
         shot=("cols", dict(left=("Shared", ["Your settings", "What skills remember", "Your library of skills",
                                             "Language and location"]),
                            right=("Kept on each", ["Its voice", "Its microphone", "Its wake word",
                                                    "What you mark as local"]))), gap=0.4),

    # 5 – my.emkay.ai
    dict(t="On my.emkay.ai, choose which Emkay gets which skill.",
         shot=img(S + "my-install.png", (0.0, 0.0, 1.0), (0.0, 0.08, 0.55)), gap=0.4),

    # 6 – teach one, and they all know
    dict(t=None, dur=2.3, shot=("face", {}), tag="My phone", cap="Hey Emkay – what's our dog called?", listen=True),
    dict(t="Bella. You taught me that on the bedroom tablet.", gap=0.4),

    # 7 – private
    dict(t="Sealed with a secret only your devices know – no account, no server of ours.",
         shot=("card", dict(title="Only yours", sub=["Sealed with a secret only your devices know",
                                                     "No account · no server of ours"])), gap=0.4),

    # 8 – the parts, and the end
    dict(t="My Emkay – in Emkay's menu, and on my.emkay.ai.", shot=("logos", {}), reveal=len(LOGOS), gap=0.5),
    dict(t="One assistant, wherever you are.", shot=("face", dict(url="my.emkay.ai", cy=400, scale=1.2)), gap=0.5),
    dict(t=None, dur=3.2, end=True, shot=("card", dict(logo=True, title="My Emkay",
         sub=["my.emkay.ai · Emkay's menu → Connections → My Emkay", "emkay.ai · github.com/emkay-voice · Built on OpenVoiceOS"]))),
]


def tts(text):
    """Spelling for Alan (en_GB)."""
    rep = [("my.emkay.ai", "my dot emkay dot A I"), ("emkay.ai", "emkay dot A I"), ("OpenVoiceOS", "Open Voice O S")]
    for a, b in rep:
        text = text.replace(a, b)
    return text
