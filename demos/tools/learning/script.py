"""Learning with Emkay – teachers, practice and quizzes, by voice. About 50 seconds, for Show and tell on
the OVOS Matrix, and for the Emkay store (where the skills are coming).

Every picture is the skill's own screen (stills.py): the practice skills' quiz cards, the music teacher's
keyboard, chord chart and tuner, the dance teacher's steps, the exercise coach's figures, the drawing
teacher's animals – and blocks.emkay.ai, where Emkay explains a guided example block by block.
Built with ../film/build.py – see README.md.
"""

S = "shots/"
YOU = "You"
FINAL = "emkay-learning.mp4"
MUSIC = ("swing", ["drums", "bass", "piano", "brass", "sax"], "entertainer")   # glad and playful, still low
LEVEL = 0.22
LOGO = "logos/emkay.png"
COLS = 6
ICONS_ONLY = True

# every teacher, practice and learning skill, as on the store's front page
LOGOS = [(g, g) for g in [
    "math-practice", "geography-practice", "geometry-practice", "science-practice", "music-teacher",
    "dance-teacher", "exercise-coach", "drawing", "trivia-quiz", "blocks", "fallback-learn", "geography",
    "geometry", "calculator", "convert", "morse-code", "nato-alphabet"]]


def img(name, a=(0.0, 0.0, 1.0), b=(0.03, 0.03, 0.94)):
    return ("img", S + name + ".png", a, b)


def seq(*names, step=0.8):
    return ("seq", [S + n + ".png" for n in names], step)


ITEMS = [
    # 1 – the hook: times tables at the kitchen table
    dict(t=None, dur=2.6, shot=("face", {}), cap="Hey Emkay – let's practise times tables!", listen=True, pre=0.3),
    dict(t="Seven times eight?", shot=img("math-ask"), gap=0.2),
    dict(t=None, dur=1.5, cap="Fifty-six!", listen=True),
    dict(t="Right!", shot=img("math-right"), gap=0.4),

    # 2 – the title
    dict(t=None, dur=2.0, shot=("card", dict(logo=True, title="Learning with Emkay",
                                            sub=["Teachers, practice and quizzes – all by voice."]))),

    # 3 – practice for school
    dict(t="Times tables and maths.", shot=img("maths"), gap=0.15),
    dict(t="Maps and flags.", shot=img("geography"), gap=0.15),
    dict(t="Shapes and Pythagoras.", shot=img("geometry"), gap=0.15),
    dict(t="Planets, atoms and the periodic table.", shot=img("science"), gap=0.4),

    # 4 – the music teacher
    dict(t="Learn piano, guitar or bass – and tune up as you go.",
         shot=seq("music-piano", "music-guitar", "music-tuner", step=1.25), gap=0.4),

    # 5 – moving
    dict(t="Dance at home: cha-cha, swing and waltz.", shot=img("dance-three", (0.0, 0.0, 1.0), (0.02, 0.05, 0.96)),
         gap=0.2),
    dict(t="Or gentle exercises with a chair.", shot=img("exercise-chair"), gap=0.4),

    # 6 – the drawing teacher
    dict(t="Draw along with me, line by line.", shot=img("drawing", (0.0, 0.0, 0.42), (0.0, 0.0, 1.0)), gap=0.4),

    # 7 – the other way round: you teach Emkay
    dict(t=None, dur=2.4, shot=("face", {}), cap="Hey Emkay – what's our dog called?", listen=True),
    dict(t="I don't know yet – teach me?", gap=0.2),
    dict(t=None, dur=1.4, cap="She's called Bella.", listen=True),
    dict(t="Bella. Got it.", gap=0.4),

    # 8 – Emkay Blocks: learn to make a skill
    dict(t="And learn to make your own skills from blocks – I explain each one.",
         shot=img("blocks-2", (0.0, 0.0, 1.0), (0.08, 0.33, 0.66)), sub_top=True, gap=0.5),
    # (the subtitle on top here: Emkay's explanation of the block is at the bottom of the picture)

    # 9 – the store
    dict(t="Teachers, practice and quizzes, all coming to the Emkay store.", shot=("logos", {}),
         reveal=len(LOGOS), gap=0.6),

    # 10 – the end
    dict(t="Let's learn!", shot=("face", dict(url="emkay.ai", cy=400, scale=1.2)), gap=0.5),
    dict(t=None, dur=3.2, end=True, shot=("card", dict(logo=True, title="Learning with Emkay",
         sub=["Coming to the Emkay store", "emkay.ai · github.com/emkay-voice · Built on OpenVoiceOS"]))),
]


def tts(text):
    """Spelling for Alan (en_GB)."""
    rep = [("emkay.ai", "emkay dot A I"), ("OpenVoiceOS", "Open Voice O S"), ("practise", "practice")]
    for a, b in rep:
        text = text.replace(a, b)
    return text
