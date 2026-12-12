"""Emkay Terminal – from blocks, to code, to a real shell into OpenVoiceOS, in your browser. About 65
seconds, for Show and tell on
the OVOS Matrix.

Every terminal picture is emkay-terminal itself (stills.py): man, nano on a skill's dialog, the skill
answering with the new words, xray and xray why, nano catching a missing comma in mycroft.conf and showing
it as YAML, and emkay debug. The point all the way through: nothing to install, no account – it all
runs in your browser. Built with ../film/build.py – see README.md.
"""

S = "shots/"
YOU = "You"
FINAL = "emkay-terminal.mp4"
MUSIC = ("blues", ["drums", "bass", "piano", "organ"], "mountain_king")   # sly and easy, low under the voice
LEVEL = 0.2
LOGO = "logos/emkay.png"
LOGOS = [("blocks", "Emkay Blocks"), ("code", "Emkay Code"), ("terminal", "Emkay Terminal")]
COLS = 3

TOP = (0.03, 0.04, 0.62)        # the top left of the terminal, where the text is
FULL = (0.0, 0.0, 1.0)


def img(name, a=FULL, b=(0.03, 0.03, 0.94)):
    return ("img", S + name + ".png", a, b)


def seq(*names, step=0.8):
    return ("seq", [S + n + ".png" for n in names], step)


ITEMS = [
    # 1 – the hook: a look under the hood – how deep? – made easy, but it's all there
    dict(t=None, dur=2.6, shot=("face", {}), cap="Hey Emkay – can I look under your hood?", listen=True, pre=0.3),
    dict(t="Of course. How deep do you want to go?", gap=0.35),
    dict(t="I'm OpenVoiceOS, wrapped up and made easy – but it's all still there.", gap=0.15),
    dict(t="Go as deep as you're curious: from blocks, to code, to a real terminal.", shot=("logos", {}),
         reveal=3, gap=0.3),
    dict(t="Snap a skill together from blocks.", shot=img("blocks", (0.0, 0.0, 1.0), (0.08, 0.33, 0.66)),
         sub_top=True, gap=0.1),
    dict(t="Write it in the real VS Code, with me next to it.", shot=img("code"), gap=0.3),

    # 2 – the title
    dict(t=None, dur=2.2, shot=("card", dict(logo=True, title="Emkay Terminal",
                                            sub=["The next step down: a real shell into OpenVoiceOS.",
                                                 "Nothing to install · no account"]))),

    # 3 – what it is
    dict(t="A real terminal, right inside me – and it all runs in your browser.",
         shot=img("welcome", FULL, TOP), gap=0.2),

    # 4 – for the first-timer
    dict(t="Never used one? man explains every command in plain words.",
         shot=seq("man-1", "man-2", "man", step=0.4), gap=0.2),

    # 5 – change a skill, hear the difference
    dict(t="Change what a skill says in nano,", shot=seq("skill", "nano", "nano-edit", step=0.8), gap=0.05),
    dict(t="reload it, and ask.", shot=img("say-hello", FULL, TOP), gap=0.1),
    dict(t="Hi Andreas – this answer is mine now!", gap=0.3),

    # 6 – xray
    dict(t="xray shows who took a question, what it said, and how long it took.",
         shot=seq("xray-type-1", "xray", step=0.5), gap=0.1),
    dict(t="And why your skill didn't get it.", shot=img("why", TOP, (0.03, 0.2, 0.62)), gap=0.3),

    # 7 – settings files (the subtitle on top: nano says what is wrong on its bottom line)
    dict(t="A missing comma in mycroft.conf", shot=img("conf", FULL, TOP), gap=0.05),
    dict(t="is caught before it's saved.", shot=img("conf-broken", (0.0, 0.3, 0.7), (0.03, 0.38, 0.62)),
         sub_top=True, gap=0.2),
    dict(t="Or edit it as YAML – it's still saved as JSON.", shot=img("conf-yaml", FULL, TOP), gap=0.3),

    # 8 – the rest
    dict(t="About a hundred commands – and from a log to a GitHub issue in one pipe.",
         shot=("card", dict(title="Into GitHub", sub=["You read it and post it yourself."], code="emkay debug | issue")),
         gap=0.3),

    # 9 – where else
    dict(t="It's in Emkay Code, and on Emkay Home too.",
         shot=("card", dict(title="Also here", sub=["Emkay Code · Emkay Home"], code="emkay-home shell")), gap=0.3),

    # 10 – the end
    dict(t="Easy to start, all the way down. Nothing to install, no account.",
         shot=("face", dict(url="app.emkay.ai", cy=400, scale=1.2)), gap=0.4),
    dict(t=None, dur=3.4, end=True, shot=("card", dict(logo=True, title="Emkay Terminal",
         sub=["Blocks · Code · Terminal – as deep as you like",
              "About Emkay → Terminal · not on by default",
              "app.emkay.ai · dev.emkay.ai/terminal · Built on OpenVoiceOS"]))),
]


def tts(text):
    """Spelling for Alan (en_GB)."""
    rep = [("mycroft.conf", "mycroft dot conf"), ("xray", "X-ray"), ("YAML", "yammel"), ("JSON", "jay-son"),
           ("ssh", "S S H"), ("pip", "pip"), ("OpenVoiceOS", "Open Voice O S"), ("app.emkay.ai", "app dot emkay dot A I"),
           ("man explains", "man, explains")]
    for a, b in rep:
        text = text.replace(a, b)
    return text
