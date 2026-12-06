"""Draw the games' own screens, big: each skill's engine plays a few moves and its picture.py draws the screen
(800×500 SVG), which cairosvg renders at 1920 wide into shots/.

usage: python stills.py   (the skills' repos in $GAMES, default ~/WORK/.video-games/repos)

The skill's __init__ (OVOS) is never imported: engine.py and picture.py are loaded as parts of a stand-in package.
"""
import importlib.util
import json
import os
import sys
import types
from pathlib import Path

import cairosvg

HERE = Path(__file__).resolve().parent
GAMES = Path(os.environ.get("GAMES", Path.home() / "WORK" / ".video-games" / "repos"))
SHOTS = HERE / "shots"
SHOTS.mkdir(exist_ok=True)


def skill(repo):
    """engine and picture of a skill, loaded without its __init__."""
    root = GAMES / repo
    name = repo.replace("-", "_")
    pkg = types.ModuleType(name)
    pkg.__path__ = [str(root)]
    sys.modules[name] = pkg
    mods = {}
    for part in ("spoken_numbers", "boardgame", "engine", "picture"):
        f = root / f"{part}.py"
        if not f.exists():
            continue
        spec = importlib.util.spec_from_file_location(f"{name}.{part}", f)
        m = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = m
        spec.loader.exec_module(m)
        setattr(pkg, part, m)
        mods[part] = m
    return root, mods


def words(root, file):
    w = json.loads((root / "locale" / "en-US" / file).read_text(encoding="utf-8"))
    if isinstance(w.get("say"), dict):
        w["say"] = {k: (v[0] if isinstance(v, list) else v) for k, v in w["say"].items()}
    return w


def save(svg, name, width=1920):
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(SHOTS / f"{name}.png"), output_width=width)
    print("drew", name)


def play(repo, file, utterances, name, **new):
    root, m = skill(repo)
    w = words(root, file)
    g = m["engine"].new_game(**new)
    game = m["engine"].Game(g, w)
    for u in utterances:
        print("  >", u, "|", str(game.handle(u))[:110])
    return m, g, w, game


def tool(repo, name):
    spec = importlib.util.spec_from_file_location(f"{repo}_{name}", GAMES / repo / "tools" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def board_games():
    # Ludo: Dad, Anna and Emkay, a few rounds in, Emkay to move
    m, g, w, _ = play("ovos-skill-ludo", "ludo.json", ["play ludo", "dad is green, anna is red and you are blue"],
                      "ludo", seed=3)
    g.update(pieces={"green": [17, 30, -1, -1], "yellow": [-1] * 4, "blue": [9, 22, -1, -1], "red": [12, -1, -1, -1]},
             turn="blue", rolled=[4])
    save(m["picture"].compose(g, w), "ludo")
    # Yatzy: a few lines filled in on both sheets, the last roll of a turn on the table
    m, g, w, _ = play("ovos-skill-yatzy", "yatzy.json", ["play yatzy", "roll"], "yatzy", seed=5)
    g["sheet"] = {"you": {"ones": 3, "threes": 9, "fives": 20, "pair": 10, "house": 23},
                  "emkay": {"twos": 6, "fours": 16, "sixes": 24, "two_pairs": 18, "chance": 25}}
    g.update(dice=[6, 6, 6, 6, 2], rolls=2, round=6)
    save(m["picture"].compose(g, w), "yatzy")
    m, g, w, _ = play("ovos-skill-kalaha", "kalaha.json", ["play kalaha", "three", "five", "two"], "kalaha", seed=5)
    save(m["picture"].compose(g, w), "kalaha")
    m, g, w, _ = play("ovos-skill-chess", "chess.json", ["play chess", "e2 to e4", "g1 to f3", "f1 to c4"], "chess",
                      seed=5)
    save(m["picture"].compose(g, w), "chess")


def more_board_games():
    for repo, file, said in [
            ("mill", "mill.json", ["play mill", "1", "5", "22", "13", "10"]),
            ("checkers", "checkers.json", ["play checkers", "24 to 20", "21 to 17", "22 to 17", "23 to 19", "20 to 11"]),
            ("snakes-and-ladders", "snakes_and_ladders.json", ["play snakes and ladders"] + ["roll"] * 8),
            ("backgammon", "backgammon.json", ["play backgammon", "roll", "13 to 9", "13 to 9", "24 to 20", "24 to 20",
                                               "roll"]),
            ("four-in-a-row", "four_in_a_row.json", ["play four in a row", "4", "3", "5", "4", "2"]),
            ("reversi", "reversi.json", ["play reversi", "d3", "e6", "c3"]),
            ("code-breaker", "codebreaker.json", ["play code breaker", "red blue green yellow", "blue red yellow purple",
                                                  "green orange red blue", "red green blue orange"])]:
        m, g, w, _ = play(f"ovos-skill-{repo}", file, said, repo, seed=4)
        save(m["picture"].compose(g, w), repo)


def arcade():
    m, g, w, game = play("ovos-skill-pixman", "pixman.json", [], "pixman", seed=7)
    bot = tool("ovos-skill-pixman", "bot")
    for _ in range(40):
        game.handle(w["ways"][bot.choose(game)][0])
    save(m["picture"].compose(g, w), "pixman")
    root, m = skill("ovos-skill-star-patrol")
    w = words(root, "starpatrol.json")
    game = m["engine"].Game(m["engine"].new_game(7), w)
    bot = tool("ovos-skill-star-patrol", "bot")
    # fly until there are Krakons on the viewscreen, then raise the shields
    for _ in range(200):
        if game.in_quadrant("K"):
            break
        game.handle(bot.turn(game, m["engine"]))
    game.handle(bot.command(w, "shields", 600))
    save(m["picture"].compose(game), "star-patrol")


def adventure(plugin, room, name, place=None, voice=None, quiet=()):
    """A room of an adventure plugin, drawn by ovos-skill-adventure's own picture.py. place: items put
    somewhere for the picture ({item: (room, [x, y, size])}); voice: the voice that is speaking (its lamp on);
    quiet: voices left out of the picture."""
    root, m = skill("ovos-skill-adventure")
    folder = GAMES / plugin
    data = json.loads((folder / "adventure.json").read_text(encoding="utf-8"))
    for item, (where, at) in (place or {}).items():
        data["items"][item].update({"in": where, "at": at})
        data["items"][item].pop("hidden", None)
    for v in quiet:
        data.get("voices", {}).pop(v, None)
    texts = json.loads((folder / "locale" / "en-US" / "adventure.json").read_text(encoding="utf-8"))
    pictures = {f.stem: f.read_text(encoding="utf-8") for f in sorted((folder / "pictures").glob("*.svg"))}
    adv = m["engine"].Adventure(data.get("id", plugin), data, texts, pictures)
    w = words(root, "adventure.json")
    e = m["engine"].Engine(adv, adv.new_game(), w)
    e.g["room"] = room
    e.g.setdefault("seen", [])
    if voice:
        e.voice = voice
    save(m["picture"].compose(adv, e, adv.title), name)


def adventures():
    # the old king on his throne, and Klodshans, the crown prince, beside him
    adventure("ovos-adventure-plugin-emkays-quest", "throne", "quest", quiet=["hans", "king"],
              place={"hans": ("throne", [560, 225, 175])})
    # the little Emkay robot on the workbench, the ship's red lamp speaking
    adventure("ovos-adventure-plugin-emkay-in-space", "workshop", "space", voice="aura")
    # and more: a diver at the wreck, a mummy waking in the museum, the dragon on its hoard, an egg hatching
    adventure("ovos-adventure-plugin-sunken-ship", "outside", "ship")
    adventure("ovos-adventure-plugin-night-watch", "egypt", "night-watch")
    adventure("ovos-adventure-plugin-dragons-egg", "lair", "dragons-egg", voice="dragon")
    adventure("ovos-adventure-plugin-hatchery", "nest", "hatchery", voice="owl")


def strip(repo, scale, boxes):
    """The screens in a skill's docs/screens.svg (a row of square screens), as PIL images."""
    import io
    from PIL import Image
    png = cairosvg.svg2png(url=str(GAMES / repo / "docs" / "screens.svg"), scale=scale)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    return [im.crop(tuple(int(v * scale) for v in b)) for b in boxes]


def screens():
    from PIL import Image
    # draw and guess: Emkay draws a dog, line by line, on a black screen
    for n, sq in enumerate(strip("ovos-skill-drawing", 2.7, [(x, 0, x + 400, 400) for x in (0, 430, 860)]), 1):
        im = Image.new("RGB", (1920, 1080), (0, 0, 0))
        im.paste(sq.resize((860, 860)), (530, 10))
        im.save(SHOTS / f"drawing-{n}.png")
    # the quiz: right, a question about Emkay, and the score
    cards = strip("ovos-skill-trivia-quiz", 2.25, [(x, 0, x + 260, 260) for x in (276, 828, 1104)])
    im = Image.new("RGB", (1920, 1080), (5, 7, 10))
    for n, c in enumerate(cards):
        im.paste(c.resize((580, 580)), (40 + n * 620, 250))
    im.save(SHOTS / "trivia.png")
    print("drew drawing, trivia")


if __name__ == "__main__":
    board_games()
    more_board_games()
    arcade()
    adventures()
    screens()
