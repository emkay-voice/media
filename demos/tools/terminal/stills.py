"""The screens for the Emkay Terminal film, drawn from the terminal itself (into terminal/shots/).

Each picture is emkay-terminal's own Session on the made-up Emkay its manual pictures use
(emkay_terminal.docs.DemoHost), keys typed one by one and the screen read with pyte – then drawn as a
window in Emkay's colours, 1920×1080. A few pictures are taken while typing, so the film can show a
command being typed.

    pip install "emkay-terminal[docs]"     (pyte; 0.1.0a19 or newer: xray, nano's check and YAML view)
    python terminal/stills.py
"""
import os
import tempfile
from pathlib import Path

import pyte
from PIL import Image, ImageDraw, ImageFont

from emkay_terminal import docs
from emkay_terminal.commands import xray as X
from emkay_terminal.overlay import Overlay
from emkay_terminal.session import Session

HERE = Path(__file__).resolve().parent
SHOTS = HERE / "shots"
W, H = 1920, 1080
COLS, ROWS = 96, 26
MONO = os.environ.get("MONO", "/usr/share/fonts/google-noto-vf/NotoSansMono[wght].ttf")
FONTS = Path(os.environ.get("FONTS", "/usr/share/fonts/opentype/inter"))
BG, WIN, BAR, ACCENT = (5, 7, 10), (0, 0, 0), (20, 27, 36), (34, 167, 240)
X.QUIET = 0


class Clock:
    """xray's time: each look at the clock is a little later, as on a real Emkay (heard, intent, spoken)."""
    STEPS = [0.0, 0.0, 0.21, 0.34, 1.87, 1.92, 1.95]

    def __init__(self):
        self.n, self.base = 0, 1_765_000_000.0

    def time(self):
        step = self.STEPS[min(self.n, len(self.STEPS) - 1)] + max(0, self.n - len(self.STEPS) + 1) * 0.05
        self.n += 1
        return self.base + step

    def reset(self):
        self.n, self.base = 0, self.base + 100


CLOCK = Clock()


class _Time:
    def __getattr__(self, name):
        import time
        return CLOCK.time if name == "time" else getattr(time, name)


X.time = _Time()

#: what the made-up Emkay answers – the skill that takes it, its handler and what it says
ANSWERS = {
    "what time is it": ("ovos-skill-date-time.openvoiceos", "handle_query_time", "It's twenty past two."),
    "hello": ("ovos-skill-hello-example.emkay-voice", "handle_hello", "Hello there"),
    "tell me a joke": ("ovos-skill-jokes.openvoiceos", "handle_joke",
                       "Why did the robot go on holiday? It needed to recharge."),
}


class Bus(docs._Bus):
    """The manual's bus, answering from ANSWERS – and with the hello skill's dialog as it is on disk."""

    def __init__(self, root):
        super().__init__()
        self.root = root

    def send(self, t, data=None, context=None):
        self.deliver(t, data or {})
        if t != "recognizer_loop:utterance":
            return
        said = ((data or {}).get("utterances") or [""])[0].lower().strip(" ?!.")
        if said not in ANSWERS:
            self.deliver("complete_intent_failure", {})
            self.deliver("ovos.utterance.handled", {})
            return
        sid, handler, answer = ANSWERS[said]
        if sid.startswith("ovos-skill-hello-example"):
            dialog = Path(self.root, "site", "ovos_skill_hello_example", "locale", "en-us", "hello.dialog")
            answer = dialog.read_text().split("\n")[0]
        self.deliver(f"{sid}:{handler}.intent_handler.start", {"name": handler})
        self.deliver("speak", {"utterance": answer})
        self.deliver(f"{sid}:{handler}.intent_handler.complete", {"name": handler})
        self.deliver("ovos.utterance.handled", {})


class Host(docs.DemoHost):
    def __init__(self, root):
        super().__init__(root)
        self._b = Bus(root)
        self.timers = []

    def reload_skill(self, sid):
        return {"ok": True, "skill_id": sid, "seconds": 0.4, "intents": ["hello.intent", "goodbye.intent"]}

    def every(self, seconds, fn):
        self.timers.append(fn)
        return lambda: fn in self.timers and self.timers.remove(fn)


def font(size, bold=False):
    f = ImageFont.truetype(MONO, size)
    try:
        f.set_variation_by_axes([700 if bold else 400])
    except Exception:
        pass
    return f


def draw(screen, title="Emkay Terminal"):
    """The screen as a window on Emkay's dark background."""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    size = 29
    regular, bold = font(size), font(size, True)
    cw = regular.getlength("M")
    lh = int(size * 1.32)
    ww, wh = int(COLS * cw + 56), ROWS * lh + 40 + 56
    x0, y0 = (W - ww) // 2, (H - wh) // 2
    d.rounded_rectangle((x0, y0, x0 + ww, y0 + wh), 18, fill=WIN, outline=(35, 44, 56), width=2)
    d.rounded_rectangle((x0, y0, x0 + ww, y0 + 56), 18, fill=BAR)
    d.rectangle((x0, y0 + 38, x0 + ww, y0 + 56), fill=BAR)
    for i, c in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        d.ellipse((x0 + 22 + i * 30, y0 + 19, x0 + 40 + i * 30, y0 + 37), fill=c)
    tf = ImageFont.truetype(str(FONTS / "Inter-SemiBold.otf"), 24)
    d.text((x0 + ww / 2, y0 + 28), title, fill=(200, 210, 222), font=tf, anchor="mm")
    tx, ty = x0 + 28, y0 + 56 + 20
    for y in range(ROWS):
        line = screen.buffer[y]
        for x in range(COLS):
            ch = line[x]
            colour = docs._colour(ch.fg)
            rgb = tuple(int(colour[i:i + 2], 16) for i in (1, 3, 5))
            px, py = tx + x * cw, ty + y * lh
            if ch.reverse:
                d.rectangle((px, py, px + cw + 1, py + lh), fill=rgb)
                rgb = (0, 0, 0)
            if ch.data.strip():
                d.text((px, py + lh - 8), ch.data, fill=rgb, font=bold if ch.bold else regular, anchor="ls")
    cx, cy = screen.cursor.x, screen.cursor.y
    if not screen.cursor.hidden:
        d.rectangle((tx + cx * cw, ty + cy * lh + 4, tx + (cx + 1) * cw, ty + (cy + 1) * lh - 2), fill=ACCENT)
    return im


def run(steps, setup=None):
    """Type `steps` into a fresh terminal: a string is typed, ("snap", name) saves a picture,
    ("tick",) lets xray's timers run."""
    screen = pyte.Screen(COLS, ROWS)
    stream = pyte.Stream(screen)
    root = tempfile.mkdtemp()
    host = Host(root)
    if setup:
        setup(root)
    s = Session(lambda text: stream.feed(text), host=host, lang="en", cols=COLS, rows=ROWS,
                overlay=Overlay(os.path.join(root, "ov")), history_file=None)
    s.fs.home = s.fs.cwd = root
    s.env["HOME"] = root
    s.rc = False
    s.start()
    for step in steps:
        if isinstance(step, tuple) and step[0] == "snap":
            draw(screen).save(SHOTS / f"{step[1]}.png")
            print("  ", step[1])
        elif isinstance(step, tuple) and step[0] == "tick":
            for _ in range(4):
                for fn in list(host.timers):
                    fn()
        else:
            if "\r" in step:
                CLOCK.reset()
            s.feed(step)


def typed(line, name, parts=3):
    """Pictures of `line` part of the way typed (name-1, name-2 …), then the whole line with Enter."""
    out = []
    for i in range(1, parts):
        part = line[:len(line) * i // parts]
        out += [part, ("snap", f"{name}-{i}"), "\x7f" * len(part)]
    return out + [line + "\r"]


CONF = '''{
  "lang": "en-us",
  "listener": {
    "wake_word": "hey_emkay"
  }
  "play_wav_cmdline": "paplay %1"
}
'''


def conf(root):
    os.makedirs(os.path.join(root, ".config", "mycroft"), exist_ok=True)
    with open(os.path.join(root, ".config", "mycroft", "mycroft.conf"), "w") as f:
        f.write(CONF)


def main():
    SHOTS.mkdir(exist_ok=True)
    skill = "/opt/emkay/skills/ovos-skill-hello-example.emkay-voice"
    run([("snap", "welcome")])
    run(["clear\r"] + typed("man ls", "man") + [("snap", "man")])
    run(["clear\r", f"cd {skill}\r", "ls\r", "cat locale/en-us/hello.dialog\r", ("snap", "skill")])
    run(["clear\r", f"cd {skill}\r", "nano locale/en-us/hello.dialog\r", ("snap", "nano"),
         "\x0b", "Hi Andreas – this answer is mine now!\r", ("snap", "nano-edit"), "\x13", "\x18",
         "clear\r", "emkay skills reload ovos-skill-hello-example.emkay-voice\r",
         'ovos-say-to "hello"\r', ("snap", "say-hello")])
    run(["clear\r", 'ovos-say-to "what time is it"\r', "clear\r"] + typed("xray", "xray-type", 2)
        + [("tick",), ("snap", "xray")])
    run(["clear\r", 'xray why "hello" ovos-skill-hello-example.emkay-voice\r', ("tick",),
         'xray why "tell me a joke" ovos-skill-hello-example.emkay-voice\r', ("tick",), ("snap", "why")])
    run(["clear\r", "nano ~/.config/mycroft/mycroft.conf\r", ("snap", "conf"), "\x13", ("snap", "conf-broken")],
        setup=conf)
    run(["clear\r", "nano ~/.config/mycroft/mycroft.conf\r", "\x13", "n", ",", "\x13", "\x1by",
         ("snap", "conf-yaml")], setup=conf)
    run(["clear\r", "emkay debug | head -n 20\r", ("snap", "debug")])


if __name__ == "__main__":
    main()
