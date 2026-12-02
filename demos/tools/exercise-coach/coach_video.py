"""The exercise coach video: Emkay's coach with the jam band, on ovos-phal-plugin-midi's synth.

usage: python3 coach_video.py [--frames t1,t2,...]   (frames = test stills only)

Everything in it is the real thing, made offline: the pictures are drawn by the coach's own drawing.py
(still() and overlay() from the skill, the same frames it sends to the screen), the music is the events
ovos-skill-jamband sends for the coach's background (band.py) played by ovos-phal-plugin-midi's synth,
the voice is Alan (en_GB-alan-low, Emkay's English voice) saying the coach's own English lines, and the
timing follows the coach's rules: the intro is long enough to name the music and count "three, two,
one" in the exercise's own time, "now!" comes on the first bar with the whole band, the figure waits in
its starting position until then and goes back to it after the last one, and the band ends on a chord.
"""
import hashlib
import io
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import cairosvg
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "promo" / "build"))   # the promo's face
import band  # noqa: E402
import visage  # noqa: E402
from ovos_skill_exercise_coach import overlay, still
from ovos_skill_exercise_coach.drawing import breath_frame

HERE = Path(__file__).resolve().parent
COACH = Path(sys.modules["ovos_skill_exercise_coach"].__file__).parent
TEXTS = json.loads((COACH / "locale/en-US/coach.json").read_text())
EXERCISES = json.loads((COACH / "exercises.json").read_text())
OWN = {}
for p in sorted((COACH / "tunes").glob("*.json")):
    OWN[f"coach:{p.stem}"] = dict(json.loads(p.read_text()), id=f"coach:{p.stem}")

VOICE = str(HERE / "voices" / "en_GB-alan-low.onnx")
OUT = HERE / "build"
(OUT / "vo").mkdir(parents=True, exist_ok=True)
SR, FPS, W, H = 44100, 30, 1920, 1080
BG, INK, MUTED, ACCENT = (6, 8, 13), (232, 237, 245), (150, 165, 188), (42, 163, 240)
CHIP, CHIP_EDGE = (20, 27, 38), (35, 48, 70)
FONT = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
MUSIC_GAIN = 0.42           # steady under the voice, as the coach asks for it
NUMBERS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}


def font(weight, size):
    return ImageFont.truetype(FONT.format(weight), size)


def tts(text):
    for a, b in (("emkay.ai", "emkay dot A I"), ("OpenVoiceOS", "Open Voice O S"), ("MIDI", "midi")):
        text = text.replace(a, b)
    return text


def voice(text):
    """Alan saying `text`, trimmed of Piper's own silence, at SR."""
    key = hashlib.md5((VOICE + "1.0" + text).encode()).hexdigest()[:12]
    path = OUT / "vo" / f"{key}.wav"
    if not path.exists():
        subprocess.run([sys.executable, "-m", "piper", "-m", VOICE, "-f", str(path)],
                       input=tts(text).encode(), check=True, capture_output=True)
    a, sr = sf.read(path)
    a = a.mean(1) if a.ndim > 1 else a
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.06 * sr)]
    idx = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
    return np.interp(idx, np.arange(len(a)), a)


# ---------------------------------------------------------------- the timeline
SPEECH, SCENES, MUSIC = [], [], []     # what is said, what is on screen, what the band plays
LISTEN = []                            # (from, to): the face listens


def say(t, text, sub=True):
    """Alan says `text` from t; the time he is done."""
    a = voice(text)
    SPEECH.append(dict(t=t, text=text, audio=a, end=t + len(a) / SR, sub=sub))
    return t + len(a) / SR


def opening(t):
    """'What workouts can we do?' - and a glimpse of them."""
    t = say(1.0, "Hi. I'm Emkay.") + 0.6
    t = say(t, "Did you know I can coach you through your exercises?") + 0.7
    ask = (t, t + 2.2)                                  # you ask; the face listens
    LISTEN.append(ask)
    SCENES.append(dict(t0=0.0, kind="face", bubble=("What workouts can we do?",) + ask))
    t = say(ask[1] + 0.3, "I can take you through these workouts.") + 0.35
    glimpse = [("Chair exercises.", "seated_march", "Chair exercises"),
               ("Morning exercises.", "march_in_place", "Morning exercises"),
               ("Stretching.", "overhead_reach", "Stretching"),
               ("And breathing.", None, "Box breathing")]
    for line, ex, title in glimpse:
        motion = ({"exercise": ex, "mirror": False, "start": t, "tempo": float(EXERCISES[ex].get("tempo", 2))}
                  if ex else {"breath": "in", "seconds": 4.0, "start": t})
        SCENES.append(dict(t0=t, kind="picture", title=title, motion=motion))
        t = say(t + 0.25, line) + 0.9
    return t


def exercise(t, name, total, step, choice, style, parts, tune, explain):
    """One exercise, as the coach runs it with music."""
    words = TEXTS["exercises"][name]
    tempo = float(EXERCISES[name]["tempo"])
    title = words["name"].capitalize()
    scene = dict(t0=t, kind="exercise", name=name, title=title, step=step, tempo=tempo, total=total)
    SCENES.append(scene)
    scene["demo"] = t                                   # moving while it is explained
    t = say(t + 0.3, (TEXTS["say"]["first"] if explain else TEXTS["say"]["next"]).format(name=words["name"]))
    if explain:
        for line in words["how"]:
            t = say(t + 0.35, line)
        t = say(t + 0.35, TEXTS["say"]["times"].format(count=NUMBERS[total]).capitalize())
    scene["ready"] = t + 0.5                            # the starting position, still, from "here we go"
    t = say(t + 0.5, "Here we go.")
    # the music: an intro long enough to name it and count three, two, one in the exercise's time
    bar_start = t + 0.8
    intro = max(4, math.ceil((4.0 + 3 * tempo) / band.BAR))
    top = bar_start + intro * band.BAR
    tn = say(t + 0.15, "Get ready – the music is {name}{style}.".format(
        name=OWN[tune]["names"][0] if tune in OWN else _title(tune),
        style="" if choice in (OWN.get(tune) or {}).get("styles", []) else ", as " + TEXTS["music"][choice]))
    x = tn + 3 * tempo
    start = max(top, bar_start + math.ceil((x - bar_start) / band.BAR - 1e-9) * band.BAR)
    for i in (3, 2, 1):
        say(start - i * tempo, NUMBERS[i])
    for k in range(1, total + 1):
        word = "Now!" if k == 1 else ("Last one!" if k == total and total >= 5 and tempo >= 2 else NUMBERS[k])
        say(start + (k - 1) * tempo, word)
    end = start + total * tempo
    end_bar = math.ceil((end - bar_start) / band.BAR - 1e-9)
    events, scene["tune"] = band.background(style, parts, tune, intro, end_bar, own=OWN)
    MUSIC.append((bar_start, events))
    scene.update(start=start, end=end, music=(bar_start, bar_start + end_bar * band.BAR + 2.5),
                 style=TEXTS["music"][choice])
    t = say(end + 0.45, "Nice!")
    return max(t, bar_start + end_bar * band.BAR + 2.2) + 0.4


def _title(tune):
    from ovos_skill_jamband import tunes as T
    return T.title_of(T.every()[tune], "en")


def ending(t):
    SCENES.append(dict(t0=t, kind="card", chips=["ovos-skill-exercise-coach", "ovos-skill-jamband",
                                                  "ovos-phal-plugin-midi"]))
    t = say(t + 0.5, "Three skills, working together on the OpenVoiceOS bus.") + 0.4
    t = say(t, "The exercise coach asks the jam band for music. The jam band plays it on the MIDI plugin's "
               "synthesizer, in time with every count.") + 0.4
    t = say(t, "All open source, in the Emkay store.") + 0.4
    SCENES.append(dict(t0=t, kind="final"))
    t = say(t + 0.3, "In your browser at emkay.ai, or on any OpenVoiceOS device.") + 2.5
    return t


def timeline():
    t = opening(0.0)
    t = exercise(t + 0.3, "arm_raise", 6, (1, 3), "piano", "march", ["piano", "bass"], "entertainer", True)
    t = exercise(t + 0.3, "squat", 3, (2, 3), "funk", "funk", ["drums", "bass", "guitar", "piano", "brass"],
                 "coach:up_and_hop", False)
    t = exercise(t + 0.3, "seated_march", 8, (3, 3), "reggae", "reggae", ["drums", "bass", "guitar", "organ"],
                 "can_can", False)
    return ending(t + 0.3)


# ---------------------------------------------------------------- sound
def mix(total):
    n = int((total + 0.5) * SR)
    vo = np.zeros(n)
    for sp in SPEECH:
        a = int(sp["t"] * SR)
        seg = sp["audio"][: max(0, n - a)]
        vo[a:a + len(seg)] += seg
    mus = np.zeros((n, 2))
    for offset, events in MUSIC:
        last = max(e[0] for e in events) + 3.0
        m = band.render(events, last)
        a = int(offset * SR)
        seg = m[: max(0, n - a)]
        mus[a:a + len(seg)] += seg
    peak = np.percentile(np.abs(mus[np.abs(mus).sum(1) > 0]), 99.5) if np.abs(mus).max() > 0 else 1
    out = mus / peak * MUSIC_GAIN + np.repeat(vo[:, None], 2, 1) * 1.1
    out /= max(1.0, np.abs(out).max() / 0.97)
    sf.write(OUT / "mix.wav", out, SR)
    # the mouth: loudness and brightness of the voice per frame (as the promo does it)
    hop = SR // FPS
    nfr = int(total * FPS) + 1
    amp = np.array([np.sqrt(np.mean(vo[i * hop:(i + 1) * hop] ** 2)) if i * hop < n else 0 for i in range(nfr)])
    amp = np.clip(amp / (np.percentile(amp[amp > 0], 90) + 1e-9), 0, 1.2)
    cent = np.zeros(nfr)
    freqs = np.fft.rfftfreq(hop, 1 / SR)
    for i in range(nfr):
        seg = vo[i * hop:(i + 1) * hop]
        if len(seg) == hop and amp[i] > 0.05:
            sp = np.abs(np.fft.rfft(seg * np.hanning(hop)))
            cent[i] = (sp * freqs).sum() / (sp.sum() + 1e-9)
    nzc = cent[cent > 0]
    cent = np.clip((cent - np.percentile(nzc, 10)) / (np.percentile(nzc, 90) - np.percentile(nzc, 10) + 1e-9), 0, 1)
    return amp, cent


# ---------------------------------------------------------------- pictures
ANIM = {}
_png = {}


def svg_image(svg, size):
    key = hashlib.md5(svg.encode()).hexdigest()
    if key not in _png:
        if len(_png) > 400:
            _png.clear()
        png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
        _png[key] = Image.open(io.BytesIO(png)).convert("RGB")
    return _png[key]


def face(im, t, cx, cy, scale):
    i = min(int(round(t * FPS)), len(ANIM["mouth"]) - 1)
    visage.draw(im, cx, cy, scale, ANIM["mouth"][i], ANIM["eyes"][i], ANIM["listen"][i], t)


def chip(d, x, y, text, size=34, center=True):
    f = font("Medium", size)
    tw = d.textlength(text, font=f)
    x0 = x - tw / 2 - 34 if center else x
    d.rounded_rectangle((x0, y, x0 + tw + 68, y + size * 1.9), size, fill=CHIP, outline=CHIP_EDGE, width=3)
    d.text((x0 + 34, y + size * 0.95), text, font=f, fill=INK, anchor="lm")


def exercise_svg(sc, t):
    """The coach's own frame at t: moving while explained, still from 'here we go', moving from 'now!',
    back in its starting position after the last one - with the screen's overlay."""
    name, tempo = sc["name"], sc["tempo"]
    if t < sc["ready"]:
        motion, at, left = {"exercise": name, "mirror": False, "start": sc["demo"], "tempo": tempo}, t, None
    elif t < sc.get("start", 1e9):
        motion, at, left = {"exercise": name, "mirror": False, "start": t, "tempo": tempo}, t, None
    else:
        motion = {"exercise": name, "mirror": False, "start": sc["start"], "tempo": tempo}
        left = sc["end"] - t
        at = t if left > 0 else sc["start"]
    total = sc["total"] * tempo if left is not None else None
    return overlay(still(motion, at), left, total, sc["step"])


def subtitle(im, text):
    d = ImageDraw.Draw(im, "RGBA")
    f = font("Medium", 38)
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        nxt = (cur + " " + w_).strip()
        if d.textlength(nxt, font=f) > 1300 and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = nxt
    lines.append(cur)
    lh, bh = 52, 52 * len(lines) + 28
    y0 = H - 40 - bh
    bw = max(d.textlength(l, font=f) for l in lines) + 70
    d.rounded_rectangle((W / 2 - bw / 2, y0, W / 2 + bw / 2, y0 + bh), 22, fill=(0, 0, 0, 175))
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 14 + i * lh), l, font=f, fill=(255, 255, 255), anchor="ma")


def bubble(im, text):
    d = ImageDraw.Draw(im, "RGBA")
    f = font("Medium", 46)
    tw = d.textlength(text, font=f)
    x0, y0 = W / 2 - tw / 2 - 50, 90
    d.rounded_rectangle((x0, y0, x0 + tw + 100, y0 + 100), 50, fill=(255, 255, 255, 240))
    d.polygon([(W / 2 - 20, y0 + 98), (W / 2 + 20, y0 + 98), (W / 2, y0 + 128)], fill=(255, 255, 255, 240))
    d.text((W / 2, y0 + 50), text, font=f, fill=(15, 18, 25), anchor="mm")
    d.text((x0 + 30, y0 - 44), "You", font=font("Medium", 30), fill=(200, 210, 225))


def scene_frame(sc, t):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    kind = sc["kind"]
    if kind == "face":
        face(im, t, W / 2, 540, 1.5)
        text, a, b = sc["bubble"]
        if a <= t < b:
            bubble(im, text)
    elif kind in ("picture", "exercise"):
        size = 760
        if kind == "picture":
            m = sc["motion"]
            svg = still(m, t)
        else:
            svg = exercise_svg(sc, t)
        im.paste(svg_image(svg, size), ((W - size) // 2, 150))
        d.text((W / 2, 92), sc["title"].upper(), font=font("Regular", 40), fill=MUTED, anchor="mm")
        face(im, t, 1660, 520, 0.42)                      # Emkay, talking beside the picture
        d.text((70, 70), "Emkay · exercise coach", font=font("Medium", 30), fill=MUTED)
        if kind == "exercise" and sc["music"][0] <= t < sc["music"][1]:
            y = 140
            d.text((70, y), "♪", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 54),
                   fill=ACCENT)
            d.text((120, y + 6), sc["tune"], font=font("Medium", 34), fill=INK)
            d.text((120, y + 52), sc["style"], font=font("Regular", 30), fill=MUTED)
            d.text((70, y + 120), "ovos-skill-jamband", font=font("Regular", 26), fill=MUTED)
            d.text((70, y + 156), "→ ovos-phal-plugin-midi", font=font("Regular", 26), fill=MUTED)
    elif kind == "card":
        face(im, t, W / 2, 250, 0.55)
        y = 470
        for c in sc["chips"]:
            chip(d, W / 2, y, c, size=44)
            y += 120
    elif kind == "final":
        face(im, t, W / 2, 380, 0.9)
        d.text((W / 2, 700), "emkay.ai", font=font("Light", 110), fill=ACCENT, anchor="ma")
    return im


XF = 0.4
SCENE_LIST = []


def frame(i):
    t = i / FPS
    k = max(j for j, s in enumerate(SCENE_LIST) if s["t0"] <= t + 1e-9)
    sc = SCENE_LIST[k]
    im = scene_frame(sc, t)
    if k > 0 and t - sc["t0"] < XF:
        im = Image.blend(scene_frame(SCENE_LIST[k - 1], t), im, (t - sc["t0"]) / XF)
    for sp in SPEECH:
        if sp["sub"] and sp["t"] - 0.1 <= t < sp["end"] + 0.35:
            subtitle(im, sp["text"])
    return im


def render_part(args):
    a, b, path = args
    tmp = path.replace(".mp4", ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "19", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, path)
    return path


def main():
    total = timeline()
    SCENE_LIST.extend(sorted(SCENES, key=lambda s: s["t0"]))
    amp, cent = mix(total)
    n = len(amp)
    listen = np.zeros(n)
    for a, b in LISTEN:
        listen[int(a * FPS):int(b * FPS)] = 1                 # listening to the question
    ANIM["mouth"] = visage.mouth_frames(visage.viseme_track(amp, cent), FPS)
    ANIM["eyes"] = visage.eye_track(n, FPS, [(b, b + 0.25) for a, b in LISTEN])   # thinking
    ANIM["listen"] = listen
    json.dump([dict(t=round(s["t"], 2), text=s["text"]) for s in SPEECH], open(OUT / "timeline.json", "w"), indent=1)
    print(f"total {total:.1f}s, {len(SCENE_LIST)} scenes, {len(SPEECH)} lines", flush=True)
    if "--frames" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frames") + 1].split(","):
            frame(int(float(ts) * FPS)).save(OUT / f"test-{ts}.jpg", quality=90)
        return
    nfr = int(total * FPS)
    parts = 4
    bounds = [(nfr * i // parts, nfr * (i + 1) // parts, str(OUT / f"p{i:02d}.mp4")) for i in range(parts)]
    with Pool(2) as pool:
        for pth in pool.imap_unordered(render_part, [b for b in bounds if not os.path.exists(b[2])]):
            print("done", pth, flush=True)
    with open(OUT / "parts.txt", "w") as f:
        for _, _, pth in bounds:
            f.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "parts.txt"),
                    "-c", "copy", str(OUT / "video.mp4")], check=True)
    final = str(HERE / "emkay-exercise-coach.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(OUT / "video.mp4"), "-i", str(OUT / "mix.wav"),
                    "-c:v", "libx264", "-crf", "27", "-tune", "stillimage", "-c:a", "aac", "-b:a", "128k",
                    "-movflags", "+faststart", "-shortest", final], check=True)
    print("wrote", final)


if __name__ == "__main__":
    main()
