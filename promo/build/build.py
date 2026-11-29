"""Build the Emkay promo video: Emkay's voice, a funk jam, site pictures, subtitles.

usage: python3 build.py da [--frames t1,t2,...]   (frames = test stills only)
"""
import hashlib
import importlib
import json
import math
import os
import re
import subprocess
import sys
from multiprocessing import Pool

import mido
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import visage

LANG = sys.argv[1]
SCRIPT = importlib.import_module(f"script_{LANG}")
VOICE_MODEL = {"da": "voices/da_DK-talesyntese-medium.onnx",
               "en": "voices/en_GB-alan-low.onnx"}[LANG]
OUT = f"build_{LANG}"
os.makedirs(OUT + "/vo", exist_ok=True)
SR = 44100
LS = "1.06"
FPS = 30
W, H = 1920, 1080

BG = (6, 8, 13)
INK = (232, 237, 245)
MUTED = (150, 165, 188)
ACCENT = (42, 163, 240)
CHIP = (20, 27, 38)
CHIP_EDGE = (35, 48, 70)
FONT = "/usr/share/fonts/opentype/inter/Inter-{}.otf"


def font(weight, size):
    return ImageFont.truetype(FONT.format(weight), size)


# ---------------------------------------------------------------- voice
def synth(text):
    key = hashlib.md5((VOICE_MODEL + LS + text).encode()).hexdigest()[:12]
    path = f"{OUT}/vo/{key}.wav"
    if not os.path.exists(path):
        subprocess.run(["python3", "-m", "piper", "-m", VOICE_MODEL, "--length-scale", LS, "-f", path],
                       input=text.encode(), check=True, capture_output=True)
    a, sr = sf.read(path)
    if a.ndim > 1:
        a = a.mean(1)
    # trim piper's own lead/trail silence so we control the pauses
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.06 * sr)]
    idx = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
    return np.interp(idx, np.arange(len(a)), a)


PAUSE = {"...": 0.6, ".": 0.55, "?": 0.55, "!": 0.5, ":": 0.4}


def speak(text):
    """Synthesize sentence by sentence and put real pauses between them."""
    parts = re.split(r"(\.\.\.|[.?!:])\s+", text.strip() + " ")
    chunks = []
    for i in range(0, len(parts) - 1, 2):
        chunks.append(((parts[i] + parts[i + 1]).strip(), PAUSE.get(parts[i + 1], 0.5)))
    if len(parts) % 2 == 1 and parts[-1].strip():
        chunks.append((parts[-1].strip(), 0.5))
    out = []
    for j, (c, p) in enumerate(chunks):
        if not re.search(r"\w", c):
            continue
        out.append(synth(c))
        if j < len(chunks) - 1:
            out.append(np.zeros(int(p * SR)))
    return np.concatenate(out)


# ---------------------------------------------------------------- timeline
class Grid:
    def __init__(self):
        self.start = None
        self.bars = []          # (start, bpm)
        self.bpm = 112

    def bar_len(self):
        return 4 * 60 / self.bpm

    def next_boundary(self, t):
        if not self.bars:
            self.bars.append((self.start, self.bpm))
        while self.bars[-1][0] < t:
            s, b = self.bars[-1]
            self.bars.append((s + 4 * 60 / b, self.bpm))
        return self.bars[-1][0]


def layout():
    grid = Grid()
    changes = []        # (time, what)
    t = 0.4
    items = []
    for it in SCRIPT.ITEMS:
        rec = dict(it)
        rec["start"] = t
        t += it.get("pre", 0.0)
        if it.get("t"):
            audio = speak(SCRIPT.tts(it["t"]))
            rec["audio"] = audio
            rec["vstart"] = t
            t += len(audio) / SR
            rec["vend"] = t
        else:
            t += it.get("dur", 2.0)
        cue = it.get("cue")
        if cue == "start":
            grid.start = t + 0.25
            grid.bpm = 112
            grid.bars = []
            changes.append((grid.start, "start"))
            t = grid.start + it.get("hold", 0) * grid.bar_len()
            t = grid.next_boundary(t) - 0.15 * 0  # land on a bar
            t -= 0.0
        elif cue:
            b = grid.next_boundary(t + 0.05)
            if cue == "slow":
                grid.bpm = 94
                grid.bars[-1] = (b, 94)
            changes.append((b, cue))
            t = b + it.get("hold", 0) * grid.bar_len()
            t = grid.next_boundary(t - 0.01)
        if cue:
            # speak the next line just before the bar line lands
            t += 0.15
        else:
            t += it.get("gap", 0.75)
        rec["end"] = t
        items.append(rec)
    return items, changes, t


# ---------------------------------------------------------------- music (funk)
KICK, SNARE, CHH, OHH, CRASH = 36, 38, 42, 46, 49
PROG = [(50, "m7"), (55, "7"), (50, "m7"), (55, "7"), (55, "m7"), (48, "7"), (46, "maj7"), (57, "7")]


def tones(root, kind):
    return [root + i for i in {"m7": [0, 3, 7, 10], "7": [0, 4, 7, 10], "maj7": [0, 4, 7, 11]}[kind]]


def music_notes(changes, total):
    start = changes[0][0]
    notes = []
    st = dict(drums=True, bass=False, keys=False, bpm=112)
    ch = sorted(changes[1:])
    t = start
    bar_i = 0
    while t < total + 2:
        while ch and ch[0][0] <= t + 1e-6:
            what = ch.pop(0)[1]
            if what == "slow":
                st["bpm"] = 94
            elif what in ("bass", "keys"):
                st[what] = True
        beat = 60 / st["bpm"]
        full = st["bass"] and st["keys"]
        root, kind = PROG[bar_i % 8] if full else PROG[bar_i % 2]
        cyc = bar_i % 8
        # drums
        for k in (0, 1.75, 2, 2.5):
            notes.append((t + k * beat, 0.1, 9, KICK, 108))
        for b in (1, 3):
            notes.append((t + b * beat, 0.1, 9, SNARE, 102))
        notes.append((t + 3.75 * beat, 0.1, 9, SNARE, 42))
        for i in range(16):
            open_hat = full and i == 14
            notes.append((t + i * beat / 4, 0.05, 9, OHH if open_hat else CHH, 78 if i % 2 == 0 else 48))
        if full and cyc == 7:
            for i in range(4):
                notes.append((t + (3 + i / 4) * beat, 0.08, 9, SNARE, 60 + i * 12))
        if full and cyc == 0 and bar_i > 0:
            notes.append((t, 0.5, 9, CRASH, 80))
        # bass
        if st["bass"]:
            r = root - 24 if root - 24 >= 28 else root - 12
            pat = [(0, 0, 0.4), (0.75, 0, 0.2), (1.5, 12, 0.2), (2, 0, 0.3),
                   (2.75, 7, 0.2), (3.25, 10, 0.2), (3.5, 12, 0.3)]
            for p, off, d in pat:
                notes.append((t + p * beat, d * beat * 2, 1, r + off, 100))
        # keys
        if st["keys"]:
            tn = tones(root, kind)
            voicing = [p + 12 for p in tn[1:]] + [tn[0] + 24]
            pats = [((0, .5), (1, .75), (2, .5), (3, .25)), ((0, .5), (1, .5), (2, .75), (3, .5))]
            for b, x in pats[(bar_i // 2) % 2]:
                for p in voicing:
                    notes.append((t + (b + x) * beat, beat * 0.35, 2, p, 76))
        t += 4 * beat
        bar_i += 1
    return notes


def render_music(changes, total):
    notes = music_notes(changes, total)
    mid = mido.MidiFile(ticks_per_beat=480)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=500000, time=0))
    tr.append(mido.Message("program_change", channel=1, program=33, time=0))
    tr.append(mido.Message("program_change", channel=2, program=4, time=0))
    ev = []
    for s, d, c, p, v in notes:
        ev.append((int(s * 960), 1, mido.Message("note_on", channel=c, note=p, velocity=v)))
        ev.append((int((s + d) * 960), 0, mido.Message("note_off", channel=c, note=p, velocity=0)))
    ev.sort(key=lambda e: (e[0], e[1]))
    last = 0
    for tick, _, m in ev:
        m.time = tick - last
        last = tick
        tr.append(m)
    mid.save(f"{OUT}/jam.mid")
    subprocess.run(["fluidsynth", "-ni", "-q", "-g", "0.8", "-r", str(SR), "-F", f"{OUT}/jam.wav",
                    "/usr/share/sounds/sf2/FluidR3_GM.sf2", f"{OUT}/jam.mid"], check=True, capture_output=True)
    a, _ = sf.read(f"{OUT}/jam.wav", always_2d=True)
    return a


def mix(items, changes, total):
    n = int((total + 0.5) * SR)
    voice = np.zeros(n)
    speaking = np.zeros(n, bool)
    for it in items:
        if "audio" in it:
            a = int(it["vstart"] * SR)
            seg = it["audio"][: n - a]
            voice[a:a + len(seg)] += seg
            speaking[a:a + len(seg)] = True
    music = render_music(changes, total)[:n]
    mus = np.zeros((n, 2))
    mus[: len(music)] = music
    intro_end = next(it["start"] for it in items if it.get("shot", ("",))[0] == "card")
    env = np.where(speaking, 0.30, 0.55)
    i0 = int(intro_end * SR)
    env[:i0] = np.where(speaking[:i0], 0.5, 0.95)
    for it in items:
        if it.get("swell"):
            a, b = int(it["vend"] * SR), int(it["end"] * SR)
            env[a:b] = 0.9
        if it.get("end"):
            env[int(it["start"] * SR):] = 0.85
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    fade = int(3.0 * SR)
    env[-fade:] *= np.linspace(1, 0, fade)
    out = mus * env[:, None] + np.repeat(voice[:, None], 2, 1) * 1.15
    out /= max(1.0, np.abs(out).max() / 0.97)
    sf.write(f"{OUT}/mix.wav", out, SR)
    # mouth movement: voice loudness per video frame
    hop = SR // FPS
    nfr = int(total * FPS) + 1
    amp = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) if i * hop < n else 0 for i in range(nfr)])
    amp = np.clip(amp / (np.percentile(amp[amp > 0], 90) + 1e-9), 0, 1.2)
    cent = np.zeros(nfr)
    freqs = np.fft.rfftfreq(hop, 1 / SR)
    for i in range(nfr):
        seg = voice[i * hop:(i + 1) * hop]
        if len(seg) == hop and amp[i] > 0.05:
            sp = np.abs(np.fft.rfft(seg * np.hanning(hop)))
            cent[i] = (sp * freqs).sum() / (sp.sum() + 1e-9)
    nzc = cent[cent > 0]
    cent = np.clip((cent - np.percentile(nzc, 10)) / (np.percentile(nzc, 90) - np.percentile(nzc, 10) + 1e-9), 0, 1)
    return amp, cent


# ---------------------------------------------------------------- pictures
_img_cache = {}


def load(path):
    if path not in _img_cache:
        if len(_img_cache) > 6:
            _img_cache.pop(next(iter(_img_cache)))
        _img_cache[path] = Image.open(path).convert("RGB")
    return _img_cache[path]


def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


def ken_burns(path, r0, r1, u):
    im = load(path)
    iw, ih = im.size
    e = ease(u)
    x, y, w = [a + (b - a) * e for a, b in zip(r0, r1)]
    pw = w * iw
    ph = pw * 9 / 16
    px = min(max(0, x * iw), iw - pw)
    py = min(max(0, y * ih), ih - ph)
    if ph > ih:
        ph = ih
        pw = ph * 16 / 9
        px = (iw - pw) / 2
        py = 0
    return im.transform((W, H), Image.EXTENT, (px, py, px + pw, py + ph), Image.BICUBIC)


def draw_face(amp, blink, scale=1.0, cy=480):
    """Emkay-style face: ring eyes (white top, grey bottom) and a smile that talks."""
    ss = 2
    fw, fh = int(900 * scale), int(560 * scale)
    im = Image.new("RGBA", (fw * ss, fh * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = scale * ss
    cx = fw * ss / 2
    ey = 190 * s
    for side in (-1, 1):
        ex = cx + side * 150 * s
        rx, ry = 92 * s, 58 * s * (1 - 0.88 * blink)
        st = int(24 * s)
        box = (ex - rx, ey - ry, ex + rx, ey + ry)
        d.ellipse(box, outline=(120, 120, 125), width=st)
        d.arc(box, 180, 360, fill=(255, 255, 255), width=st)
    my = 370 * s
    mw = 120 * s
    open_h = amp * 70 * s
    st = int(26 * s)
    if open_h < 6 * s:
        d.arc((cx - mw, my - 70 * s, cx + mw, my + 40 * s), 25, 155, fill=(255, 255, 255), width=st)
    else:
        top = my - 10 * s
        d.chord((cx - mw * 0.85, top - open_h * 0.3, cx + mw * 0.85, top + open_h + 20 * s), 0, 180,
                fill=(255, 255, 255))
    im = im.resize((fw, fh), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), BG)
    canvas.paste(im, ((W - fw) // 2, cy - fh // 2), im)
    return canvas


def spaced(d, xy, text, f, fill, spacing):
    x, y = xy
    total = sum(d.textlength(c, font=f) for c in text) + spacing * (len(text) - 1)
    x -= total / 2
    for c in text:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + spacing


def face_at(im, t, cx, cy, scale):
    i = min(int(round(t * FPS)), len(ANIM["mouth"]) - 1)
    visage.draw(im, cx, cy, scale, ANIM["mouth"][i], ANIM["eyes"][i], ANIM["listen"][i], t)


def draw_card(o, t):
    im = Image.new("RGB", (W, H), BG)
    if o.get("face"):
        face_at(im, t, W / 2, 250, 0.55)
    d = ImageDraw.Draw(im)
    y = 400 if o.get("face") else 300
    if o.get("title"):
        f = font("Light", 130)
        spaced(d, (W / 2, y), o["title"], f, ACCENT if o.get("accent") else INK, 30 if " " not in o["title"] else 6)
        y += 190
    for line in o.get("sub", []):
        f = font("Regular", 42)
        d.text((W / 2, y), line, font=f, fill=MUTED, anchor="ma")
        y += 66
    chips = o.get("chips", [])
    if chips:
        f = font("Medium", 54)
        if not o.get("title"):
            y = H / 2 - len(chips) * 60
        else:
            y += 10
        cw = max(d.textlength(c, font=f) for c in chips)
        for c in chips:
            bw = cw + 160
            x0 = W / 2 - bw / 2
            d.rounded_rectangle((x0, y, x0 + bw, y + 96), 48, fill=CHIP, outline=CHIP_EDGE, width=3)
            d.ellipse((x0 + 34, y + 30, x0 + 70, y + 66), fill=ACCENT)
            d.line((x0 + 43, y + 49, x0 + 50, y + 57, x0 + 62, y + 40), fill=BG, width=6)
            d.text((x0 + 100, y + 48), c, font=f, fill=INK, anchor="lm")
            y += 120
    return im


def bubble(im, text):
    d = ImageDraw.Draw(im, "RGBA")
    f = font("Medium", 46)
    tw = d.textlength(text, font=f)
    x0, y0 = W / 2 - tw / 2 - 50, 70
    d.rounded_rectangle((x0, y0, x0 + tw + 100, y0 + 100), 50, fill=(255, 255, 255, 240))
    d.polygon([(W / 2 - 20, y0 + 98), (W / 2 + 20, y0 + 98), (W / 2, y0 + 128)], fill=(255, 255, 255, 240))
    d.text((W / 2, y0 + 50), text, font=f, fill=(15, 18, 25), anchor="mm")
    d.text((x0 + 30, y0 - 46), getattr(SCRIPT, "YOU", "Dig"), font=font("Medium", 30), fill=(200, 210, 225))


def wrap(text, f, d, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        nxt = (cur + " " + w_).strip()
        if d.textlength(nxt, font=f) > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = nxt
    lines.append(cur)
    return lines


def subtitle(im, text):
    d = ImageDraw.Draw(im, "RGBA")
    f = font("Medium", 40)
    lines = wrap(text, f, d, 1500)
    lh = 54
    bh = lh * len(lines) + 30
    y0 = H - 70 - bh
    bw = max(d.textlength(l, font=f) for l in lines) + 70
    d.rounded_rectangle((W / 2 - bw / 2, y0, W / 2 + bw / 2, y0 + bh), 22, fill=(0, 0, 0, 170))
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 15 + i * lh), l, font=f, fill=(255, 255, 255), anchor="ma")


def label(im, text):
    if not text:
        return
    d = ImageDraw.Draw(im, "RGBA")
    f = font("Medium", 36)
    tw = d.textlength(text, font=f)
    x0, y0 = W / 2 - tw / 2 - 40, 845
    d.rounded_rectangle((x0, y0, x0 + tw + 80, y0 + 70), 35, fill=CHIP, outline=ACCENT, width=3)
    d.text((W / 2, y0 + 35), text, font=f, fill=INK, anchor="mm")


# ---------------------------------------------------------------- frames
def blink_at(t):
    p = t % 4.3
    return max(0.0, 1 - abs(p - 0.1) / 0.09) if p < 0.2 else 0.0


def shot_frame(sh, t, amp):
    kind = sh["shot"][0]
    u = (t - sh["start"]) / max(0.1, sh["end"] - sh["start"])
    if kind == "img":
        return ken_burns(sh["shot"][1], sh["shot"][2], sh["shot"][3], u)
    if kind == "face":
        im = Image.new("RGB", (W, H), BG)
        face_at(im, t, W / 2, 495, 1.6)
        label(im, sh["label_at"](t))
        if sh["shot"][1].get("url"):
            ImageDraw.Draw(im).text((W / 2, 805), sh["shot"][1]["url"], font=font("Light", 70), fill=ACCENT, anchor="ma")
        return im
    return draw_card(sh["shot"][1], t)


def build_plan(items):
    shots = []
    for it in items:
        if it.get("shot"):
            if shots:
                shots[-1]["end"] = it["start"]
            shots.append(dict(shot=it["shot"], start=it["start"]))
    shots[-1]["end"] = items[-1]["end"]
    labels = [(it["start"], it["label"]) for it in items if "label" in it]

    def label_at(t):
        cur = ""
        for s, l in labels:
            if s <= t:
                cur = l
        return cur
    for s in shots:
        s["label_at"] = label_at
    return shots


XF = 0.4
PLAN = None
ANIM = {}


def frame(i):
    shots, items, amp = PLAN
    t = i / FPS
    a = amp[min(i, len(amp) - 1)]
    k = max(j for j, s in enumerate(shots) if s["start"] <= t + 1e-9) if t >= shots[0]["start"] else 0
    sh = shots[k]
    im = shot_frame(sh, t, a)
    if k > 0 and t - sh["start"] < XF:
        prev = shot_frame(shots[k - 1], t, a)
        im = Image.blend(prev, im, ease((t - sh["start"]) / XF))
    for it in items:
        if it.get("cap") and it["start"] <= t < it["end"]:
            bubble(im, it["cap"])
        if it.get("t") and it["vstart"] - 0.1 <= t < it["vend"] + 0.35:
            subtitle(im, it["t"])
    return im


def render_part(args):
    a, b, path = args
    tmp = path.replace(".mp4", ".part.mp4")
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, path)
    return path


def main():
    global PLAN
    items, changes, total = layout()
    amp, cent = mix(items, changes, total)
    n = len(amp)
    listen = np.zeros(n)
    squints = []
    for it in items:
        if it.get("cap") and "vstart" in it:
            a, e = int(it["start"] * FPS), int((it["vstart"] - 0.5) * FPS)
            listen[a:e] = 1
            squints.append((it["vstart"] - 0.5, it["vstart"] - 0.05))   # thinking
    s = 9.0
    while s < total:
        squints.append((s, s + 0.7))
        s += 11.0
    ANIM["mouth"] = visage.mouth_frames(visage.viseme_track(amp, cent), FPS)
    ANIM["eyes"] = visage.eye_track(n, FPS, squints)
    ANIM["listen"] = listen
    shots = build_plan(items)
    PLAN = (shots, items, amp)
    json.dump([dict(t=it.get("t"), start=round(it["start"], 2), end=round(it["end"], 2)) for it in items],
              open(f"{OUT}/timeline.json", "w"), indent=1, ensure_ascii=False)
    print(f"total {total:.1f}s, {len(shots)} shots")
    if "--frames" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frames") + 1].split(","):
            frame(int(float(ts) * FPS)).save(f"{OUT}/test-{ts}.jpg", quality=90)
        return
    nfr = int(total * FPS)
    parts = 8
    bounds = [(nfr * i // parts, nfr * (i + 1) // parts, f"{OUT}/{os.environ.get('TAG','p')}{i:02d}.mp4") for i in range(parts)]
    todo = [b for b in bounds if not os.path.exists(b[2])]
    with Pool(2) as pool:
        for pth in pool.imap_unordered(render_part, todo):
            print("done", pth, flush=True)
    with open(f"{OUT}/parts.txt", "w") as f:
        for _, _, pth in bounds:
            f.write(f"file '{pth}'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/parts.txt",
                    "-c", "copy", f"{OUT}/video.mp4"], check=True)
    final = f"emkay-promo-{LANG}.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{OUT}/video.mp4", "-i", f"{OUT}/mix.wav",
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    final + ".tmp.mp4"], check=True)
    os.replace(final + ".tmp.mp4", final)
    print("final", final)


if __name__ == "__main__":
    main()
