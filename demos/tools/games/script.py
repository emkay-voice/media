"""Games with Emkay – family games, adventures and arcade, by voice. About 50 seconds, for Show and tell on
the OVOS Matrix, and for the Emkay store (where the games are coming).

Every picture is the game's own screen: each skill's engine plays a few moves and its picture.py draws
it (stills.py), the adventures drawn by ovos-skill-adventure from the plugins' own pictures.
Built with ../film/build.py – see README.md.
"""

S = "shots/"
YOU = "You"
FINAL = "emkay-games.mp4"
MUSIC = ("disco", ["drums", "bass", "guitar", "strings"], "korobeiniki")   # a bit more go in it, still low
LEVEL = 0.24
LOGO = "logos/emkay.png"
ACCENT = (255, 200, 60)          # the games' own gold, as their screens have it
COLS = 8
ICONS_ONLY = True                # the store's front: every game's icon

# every game, in the order they come in the film
LOGOS = [(g, g) for g in [
    "ludo", "yatzy", "kalaha", "chess", "mill", "checkers", "backgammon", "reversi",
    "four-in-a-row", "snakes-and-ladders", "code-breaker", "drawing", "trivia-quiz", "emkays-quest",
    "emkay-in-space", "sunken-ship", "night-watch", "dragons-egg", "hatchery", "colossal-cave",
    "cloak-of-darkness", "egg-hunt", "pixman", "star-patrol"]]


def seq(*names, step=0.8):
    return ("seq", [S + n + ".png" for n in names], step)


ITEMS = [
    # 1 – the hook: game night
    dict(t=None, dur=2.4, shot=("face", {}), cap="Hey Emkay – let's play Ludo!", listen=True, pre=0.3),
    dict(t="Get the board and the dice. I keep the rules, and I play blue.",
         shot=("img", S + "ludo.png", (0.0, 0.0, 1.0), (0.0, 0.05, 0.95)), gap=0.4),

    # 2 – the title
    dict(t=None, dur=2.0, shot=("card", dict(logo=True, title="Games with Emkay",
                                            sub=["Family games, adventures and arcade – all by voice."]))),

    # 3 – the family games, one after another
    dict(t="Yatzy, Kalaha and chess.", shot=seq("yatzy", "kalaha", "chess", step=0.75), gap=0.2),
    dict(t="Mill, checkers, backgammon, reversi, four in a row, snakes and ladders, and Code Breaker.",
         shot=seq("mill", "checkers", "backgammon", "reversi", "four-in-a-row", "snakes-and-ladders",
                  "code-breaker", step=0.8), gap=0.3),
    dict(t="I draw, you guess.", shot=seq("drawing-1", "drawing-2", "drawing-3", step=0.6), gap=0.3),
    dict(t="And a quiz for the whole family.", shot=("img", S + "trivia.png", (0.0, 0.08, 1.0), (0.05, 0.12, 0.9)),
         gap=0.4),

    # 4 – the adventures
    dict(t="Adventures: help the old king and the crown prince.",
         shot=("img", S + "quest.png", (0.0, 0.0, 1.0), (0.25, 0.12, 0.68)), gap=0.2),
    dict(t="Wake the little robot on a lost spaceship.",
         shot=("img", S + "space.png", (0.0, 0.0, 1.0), (0.42, 0.25, 0.5)), gap=0.2),
    dict(t="Dive to a sunken ship, guard a museum at midnight, or find the dragon's egg.",
         shot=seq("ship", "night-watch", "dragons-egg", "hatchery", step=1.2), gap=0.4),

    # 5 – the arcade
    dict(t="And in the arcade: Pixman, and Star Patrol.",
         shot=("img", S + "pixman.png", (0.5, 0.05, 0.62), (0.0, 0.0, 1.0)), cut=2.0,
         after=("img", S + "star-patrol.png", (0.0, 0.05, 0.62), (0.0, 0.0, 1.0)), gap=0.4),

    # 6 – the store
    dict(t="Board games, adventures and arcade, all coming to the Emkay store.", shot=("logos", {}),
         reveal=len(LOGOS), gap=0.6),

    # 7 – the end
    dict(t="Let's play!", shot=("face", dict(url="emkay.ai", cy=400, scale=1.2)), gap=0.5),
    dict(t=None, dur=3.2, end=True, shot=("card", dict(logo=True, title="Games with Emkay",
         sub=["Coming to the Emkay store", "emkay.ai · github.com/emkay-voice · Built on OpenVoiceOS"]))),
]


def tts(text):
    """Spelling for Alan (en_GB)."""
    rep = [("emkay.ai", "emkay dot A I"), ("OpenVoiceOS", "Open Voice O S"), ("Yatzy", "Yatsy"),
           ("Kalaha", "Ka-laha")]
    for a, b in rep:
        text = text.replace(a, b)
    return text
