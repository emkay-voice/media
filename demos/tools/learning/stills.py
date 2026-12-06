"""Draw the teachers' own screens, big, into shots/: the practice skills' quiz cards (their docs/screens.svg,
and two cards drawn fresh with math-practice's own board.py), the music teacher's keyboard, chord chart and
tuner (its screen.py), the dance teacher's steps, the exercise coach's figures and the drawing teacher's
animals. The Emkay Blocks picture (blocks-2.png) is a screenshot of blocks.emkay.ai's guided example.

usage: python stills.py   (the skills' repos in $GAMES, as for ../games)
"""
import io
import os
import sys
from pathlib import Path

import cairosvg
from PIL import Image

HERE = Path(__file__).resolve().parent
GAMES = Path(os.environ.get("GAMES", Path.home() / "WORK" / ".video-games" / "repos"))
SHOTS = HERE / "shots"
SHOTS.mkdir(exist_ok=True)
W, H = 1920, 1080
BG = (5, 7, 10)


def png(svg, width=None, height=None):
    # a few signs the fonts here lack (on a device the screen's own fonts have them)
    for a, b in [("● ", ""), ("✓ ", ""), ("✗ ", ""), ("♯", "#"), ("⁺", "+"), ("⁻", "−")]:
        svg = svg.replace(a, b)
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=width,
                                                  output_height=height))).convert("RGB")


def cards(repo, picks, name, file="screens.svg"):
    """Three of the square quiz cards from a skill's docs/screens.svg, side by side, big."""
    svg = (GAMES / repo / "docs" / file).read_text(encoding="utf-8")
    scale = 2.25
    strip = png(svg, width=int(1640 * scale))
    im = Image.new("RGB", (W, H), BG)
    for n, i in enumerate(picks):
        x = int(i * 276 * scale)
        im.paste(strip.crop((x, 0, x + int(260 * scale), int(260 * scale))).resize((580, 580)), (40 + n * 620, 250))
    im.save(SHOTS / f"{name}.png")
    print("drew", name)


def one_card(body, name):
    """One quiz card (a 400×400 body, as the practice skills draw them), big in the middle."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" fill="none" stroke-linecap="round" '
           f'stroke-linejoin="round"><rect width="400" height="400" rx="28" fill="#000" stroke="#333" '
           f'stroke-width="4"/>{body}</svg>')
    im = Image.new("RGB", (W, H), BG)
    im.paste(png(svg, width=980), ((W - 980) // 2, 50))
    im.save(SHOTS / f"{name}.png")
    print("drew", name)


def maths():
    _, m = skill_parts("ovos-skill-math-practice", ["screen", "board"])
    S, B = m["screen"], m["board"]
    q = [7, "multiply", 8]
    # the sum a little smaller, so the answer fits in this machine's wider font
    one_card(S.progress([True], 5) + B.problem(q, "en-us", y=190), "math-ask")
    one_card(S.progress([True, True], 5) + '<g transform="translate(4 30) scale(0.85)">'
             + B.problem(q, "en-us", 56, True, y=150) + B.dots("multiply", 7, 8, top=210, bottom=390) + "</g>"
             + S.verdict(True), "math-right")


def skill_parts(repo, parts):
    """Some modules of a skill, loaded without its __init__ (as games/stills.py does for engines)."""
    import importlib.util
    import types
    root = GAMES / repo
    name = repo.replace("-", "_")
    pkg = types.ModuleType(name)
    pkg.__path__ = [str(root)]
    sys.modules[name] = pkg
    mods = {}
    for part in parts:
        spec = importlib.util.spec_from_file_location(f"{name}.{part}", root / f"{part}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        setattr(pkg, part, mod)
        mods[part] = mod
    return root, mods


def music():
    """The music teacher's screens (1080×1180, standing), one to a frame on its own background."""
    import base64
    _, m = skill_parts("ovos-skill-music-teacher", ["screen"])
    S = m["screen"]
    g = [67, 69, 71, 72, 74, 76, 78, 79]
    names = ["G", "A", "B", "C", "D", "E", "F♯", "G"]
    keys = {n: (names[i], str(i % 5 + 1), "root" if names[i] == "G" else ("ok" if i < 5 else "note"))
            for i, n in enumerate(g)}
    pages = {
        "piano": S.page(S.keyboard(keys) + S.note_row(names, [True] * 5 + [None] * 3, current=5),
                        title="Piano · scales", heading="G major", status="Your turn", status_kind="listen"),
        "guitar": S.page(S.chord_chart(((1, 1), (3, 3), (3, 4), (2, 2), (1, 1), (1, 1)), 1, ["E", "A", "D", "G", "B", "e"],
                                       marks={0: "ok", 1: "ok", 2: "ok", 3: "ok", 4: "ok", 5: "ok"}),
                         title="Guitar · chords", heading="F", status="Right!", status_kind="ok"),
        "tuner": S.page(S.tuner("A", -14, "too low"), title="Bass · tuner", heading="A"),
    }
    for name, uri in pages.items():
        svg = base64.b64decode(uri.split(",", 1)[1]).decode()
        im = Image.new("RGB", (W, H), (16, 20, 24))
        p = png(svg, height=1080)
        im.paste(p, ((W - p.width) // 2, 0))
        im.save(SHOTS / f"music-{name}.png")
        print("drew music-" + name)


def sheet(repo, file, name, width=1920):
    """A whole docs sheet, big, for a slow pan over it."""
    png(( GAMES / repo / "docs" / file).read_text(encoding="utf-8"), width=width).save(SHOTS / f"{name}.png")
    print("drew", name)


def subjects():
    cards("ovos-skill-geography-practice", [0, 2, 4], "geography")
    cards("ovos-skill-geometry-practice", [1, 3, 4], "geometry")
    cards("ovos-skill-science-practice", [0, 1, 4], "science")
    cards("ovos-skill-math-practice", [3, 4, 5], "maths")


def moving():
    """Three dances from the dance teacher's sheet (3 to a row, 7 rows), and two rows of the
    exercise coach's chair exercises (5 to a row), each on a frame of its own."""
    dance = Image.open(SHOTS / "dance.png")
    cw, rh = dance.width / 3, dance.height / 7
    im = Image.new("RGB", (W, H), (0, 0, 0))
    for n, (r, c) in enumerate([(0, 1), (4, 1), (6, 0)]):          # cha-cha, swing, the waltz's box step
        im.paste(dance.crop((int(c * cw), int(r * rh), int((c + 1) * cw), int((r + 1) * rh))), (n * 640, 268))
    im.save(SHOTS / "dance-three.png")
    ex = Image.open(SHOTS / "exercise.png")
    cell = ex.width / 5
    im = Image.new("RGB", (W, H), (0, 0, 0))
    for n, r in enumerate([0, 1]):
        im.paste(ex.crop((0, int(r * cell), ex.width, int((r + 1) * cell))), (0, 140 + n * int(cell)))
    im.save(SHOTS / "exercise-chair.png")
    print("drew dance-three, exercise-chair")


if __name__ == "__main__":
    maths()
    subjects()
    music()
    sheet("ovos-skill-dance-teacher", "steps.svg", "dance")
    sheet("ovos-skill-exercise-coach", "exercises.svg", "exercise")
    sheet("ovos-skill-drawing", "sheet-animals.svg", "drawing")
    moving()
