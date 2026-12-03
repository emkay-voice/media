"""Build Emkay's shorts: 9:16 videos (1080x1920) for TikTok, YouTube Shorts and Reels.

    python build.py da coach            # one short
    python build.py en                  # all of them in English
    python build.py da coach --frames 1,5,12   # test stills

Every short is made of segments (shorts.py): Emkay's face talking, the real Emkay recorded in a
phone-sized window (record.py, takes/), web pages (web.py), and clips of the demo videos. The voice is
Emkay's own Piper voice - also for what Emkay answers in a recording, so it is his words in his voice -
with big captions, the question asked in a bubble, and a band from ovos-skill-jamband underneath.
"""
import hashlib
import io
import json
import math
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import visage  # noqa: E402
from shorts import SHORTS, END, ORDER  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 44100
TAKES = HERE / "takes"
CACHE = HERE / "cache"
OUT = HERE.parent                 # media/shorts: the videos
MEDIA = OUT.parent                # media: the demo videos and Emkay's songs
VOICES = {"en": "en_GB-alan-low", "da": "da_DK-talesyntese-medium", "de": "de_DE-thorsten-medium",
          "es": "es_ES-davefx-medium", "fr": "fr_FR-siwis-medium", "it": "it_IT-riccardo-x_low",
          "nl": "nl_NL-mls-medium", "pt": "pt_PT-tugão-medium"}
LOCALE = {"en": "en-US", "da": "da-DK"}
#: words the voice says better spelled another way (only what is spoken; captions keep them)
SPOKEN = {"da": [(r"\bEmkay\b", "Em kæi"), (r"\bEmkays\b", "Em kæis"), (r"\bHey\b", "Hai"),
                 (r"\bOpenVoiceOS\b", "Open Vojs O S"), (r"\bGitHub\b", "Git hub"), (r"\bskills\b", "skils"),
                 (r"\bskill\b", "skil"), (r"\bBlocks\b", "Blåks"), (r"\bCode\b", "Koud"), (r"\bcloud\b", "klaud")],
          "en": [(r"\bOpenVoiceOS\b", "Open Voice O S")]}
BG = (6, 8, 13)
INK = (255, 255, 255)
ACCENT = (34, 167, 240)
FONT = "/usr/share/fonts/opentype/inter/Inter-{}.otf"


@lru_cache(maxsize=None)
def font(weight, size):
    return ImageFont.truetype(FONT.format(weight), size)


def pick(v, lang):
    return v.get(lang, v.get("en")) if isinstance(v, dict) else v


# -- voice ------------------------------------------------------------------------------------------

def synth(lang, text, voice=None):
    """One sentence in a Piper voice, cached; mono float at SR, Piper's own silences trimmed."""
    vname = voice or VOICES[lang]
    model = HERE / "voices" / f"{vname}.onnx"
    for pattern, spoken in SPOKEN.get(lang, []) if not voice else []:
        text = re.sub(pattern, spoken, text)
    key = hashlib.md5((vname + "|" + text).encode()).hexdigest()[:16]
    path = CACHE / "voice" / f"{key}.wav"
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-m", "piper", "-m", str(model), "--length-scale", "1.0", "-f", str(path)],
                       input=text.encode(), check=True, capture_output=True)
    a, sr = sf.read(path)
    a = a.mean(1) if a.ndim > 1 else a
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz):
        a = a[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.05 * sr)]
    return np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr)), np.arange(len(a)), a)


def speak(lang, text, voice=None, pause=0.32):
    """Text in Emkay's voice, sentence by sentence: (audio, [(start, end, sentence)])."""
    parts, out, t = [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()], [], 0.0
    timing = []
    for i, s in enumerate(parts):
        a = synth(lang, s, voice)
        timing.append((t, t + len(a) / SR, s))
        out.append(a)
        t += len(a) / SR
        if i < len(parts) - 1:
            out.append(np.zeros(int(pause * SR)))
            t += pause
    return (np.concatenate(out) if out else np.zeros(1)), timing


def chunks(sentence, start, end, most=3):
    """A sentence as caption chunks of a few words, timed by their length."""
    words = sentence.split()
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= most or (len(" ".join(cur)) > 14 and len(cur) >= 2) or w[-1:] in ",.:;!?":
            groups.append(" ".join(cur))
            cur = []
    if cur:
        groups.append(" ".join(cur))
    total = sum(len(g) + 3 for g in groups)
    out, t = [], start
    for g in groups:
        d = (end - start) * (len(g) + 3) / total
        out.append((t, t + d, g))
        t += d
    return out


# -- pictures ---------------------------------------------------------------------------------------

def take(lang, name):
    folder = TAKES / LOCALE.get(lang, lang) / name
    data = json.loads((folder / "take.json").read_text())
    data["folder"] = folder
    return data


@lru_cache(maxsize=64)
def load(path):
    return Image.open(path).convert("RGB")


def frame_at(tk, t):
    """The recorded frame showing at t seconds into the take."""
    frames = tk["frames"]
    lo, hi = 0, len(frames) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if frames[mid][1] <= t:
            lo = mid
        else:
            hi = mid - 1
    return load(str(tk["folder"] / "frames" / frames[lo][0]))


def fit(im, w=W, h=H):
    """Cover the frame with `im`, cropped in the middle."""
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.BILINEAR)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


@lru_cache(maxsize=8)
def clip_frames(src, start, dur):
    """Frames of a demo video, extracted once at FPS."""
    key = hashlib.md5(f"{src}{start}{dur}".encode()).hexdigest()[:12]
    folder = CACHE / "clips" / key
    if not folder.is_dir():
        folder.mkdir(parents=True)
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", str(src),
                        "-vf", f"fps={FPS}", str(folder / "%05d.jpg")], check=True)
    return sorted(folder.glob("*.jpg"))


def stroke_text(d, xy, text, f, fill=INK, stroke=8, anchor="mm"):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))


def wrap(d, text, f, width):
    lines, cur = [], ""
    for w in text.split():
        nxt = (cur + " " + w).strip()
        if d.textlength(nxt, font=f) > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = nxt
    return lines + ([cur] if cur else [])


def caption(im, text, y=1420, size=84):
    d = ImageDraw.Draw(im)
    f = font("Black", size)
    while size > 40 and max(d.textlength(w, font=f) for w in text.split()) > W - 140:
        size -= 6                       # a long word (a plugin's name) gets smaller letters
        f = font("Black", size)
    lines = wrap(d, text, f, W - 140)
    for i, line in enumerate(lines):
        stroke_text(d, (W / 2, y + (i - (len(lines) - 1) / 2) * size * 1.15), line, f, stroke=9)


def top_title(im, text, size=76, y=250, color=INK):
    d = ImageDraw.Draw(im)
    f = font("Black", size)
    lines = wrap(d, text, f, W - 120)
    for i, line in enumerate(lines):
        stroke_text(d, (W / 2, y + i * size * 1.12), line, f, fill=color, stroke=9)


def bubble(im, text, y=200):
    d = ImageDraw.Draw(im, "RGBA")
    f = font("Bold", 50)
    lines = wrap(d, "“" + text + "”", f, W - 260)
    bw = max(d.textlength(l, font=f) for l in lines) + 90
    bh = len(lines) * 64 + 50
    x0 = W / 2 - bw / 2
    d.rounded_rectangle((x0, y, x0 + bw, y + bh), 44, fill=(255, 255, 255, 245))
    d.polygon([(W / 2 - 26, y + bh - 2), (W / 2 + 26, y + bh - 2), (W / 2, y + bh + 34)], fill=(255, 255, 255, 245))
    for i, l in enumerate(lines):
        d.text((W / 2, y + 25 + 32 + i * 64), l, font=f, fill=(12, 16, 24), anchor="mm")


def shade(im, top=True, bottom=True):
    """Darken the top and bottom a little, so text reads over the recordings."""
    g = Image.new("L", (1, H))
    for y in range(H):
        a = 0
        if top and y < 520:
            a = int(150 * (1 - y / 520))
        if bottom and y > 1150:
            a = max(a, int(185 * min(1, (y - 1150) / 500)))
        g.putpixel((0, y), a)
    return g.resize((W, H))


SHADE = None


def darken(im):
    global SHADE
    if SHADE is None:
        SHADE = shade(None)
    black = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(black, im, SHADE)


# -- a short ----------------------------------------------------------------------------------------

class Short:
    def __init__(self, lang, name):
        self.lang, self.name = lang, name
        spec = SHORTS[name]
        self.spec = spec
        self.items = []          # (start, end, segment, data)
        self.voice = []          # (start, audio)
        self.captions = []       # (start, end, text)
        self.bubbles = []        # (start, end, text)
        self.listen = []         # (start, end): the face listens
        self.sounds = []         # (start, audio): recordings played as they are (Emkay singing)
        t = 0.0
        for seg in spec["segments"] + [END]:
            t = self.add(seg, t)
        self.total = t

    def add(self, seg, t):
        lang, kind = self.lang, seg["kind"]
        data = {}
        say = pick(seg.get("say"), lang) if seg.get("say") else None
        length = seg.get("min", 0)
        if say:
            audio, timing = speak(lang, say, pick(seg.get("voice"), lang) if seg.get("voice") else None)
            lead = seg.get("lead", 0.15)
            self.voice.append((t + lead, audio))
            for s, e, sentence in timing:
                for cs, ce, text in chunks(sentence, s, e):
                    self.captions.append((t + lead + cs, t + lead + ce, text))
            length = max(length, lead + len(audio) / SR + seg.get("tail", 0.35))
        if kind == "take" and seg.get("emkay"):
            tk = take(lang, seg["take"])
            a, b = self.span(tk, seg, lang)
            data.update(take=tk, a=a, b=b, speed=1.0)
            # what was asked: a bubble while it is asked; what Emkay said: his voice, at the time he said it
            for m in tk["marks"]:
                if m["step"][0] == "say" and a - 0.2 <= m["t"] < b:
                    self.bubbles.append((t + m["t"] - a, t + m["t"] - a + seg.get("bubble", 2.4), m["step"][1]))
            last = 0.0
            for ev in tk["events"]:
                if ev["type"].endswith("speak") and a <= ev["t"] < b and ev["text"].strip():
                    start = max(t + ev["t"] - a + 0.25, last + 0.15)
                    said = ev["text"]
                    if seg.get("sentences"):      # only the first sentences of a long answer
                        said = " ".join(re.split(r"(?<=[.!?])\s+", said)[:seg["sentences"]])
                    audio, timing = speak(lang, said)
                    self.voice.append((start, audio))
                    for s, e, sentence in timing:
                        for cs, ce, text in chunks(sentence, s, e):
                            self.captions.append((start + cs, start + ce, text))
                    last = start + len(audio) / SR
            length = max(length, b - a, last - t + 0.4)
        elif kind in ("take", "page"):
            tk = take(lang, seg["take"])
            a, b = self.span(tk, seg, lang)
            speed = seg.get("speed") or (max(1.0, (b - a) / length) if length else 1.0)
            data.update(take=tk, a=a, b=b, speed=speed)
            if not length:
                length = (b - a) / speed
            for text in [pick(seg.get("ask"), lang)] if seg.get("ask") else []:
                self.bubbles.append((t + 0.1, t + seg.get("bubble", 2.2), text))
        elif kind == "clip":
            data["frames"] = clip_frames(str(MEDIA / seg["src"]), seg["start"], seg["dur"])
            length = max(length, seg.get("show", seg["dur"]))
        elif kind == "langs":
            at, words = t + 0.25, []
            for word, voice in seg["words"]:
                audio, _ = speak(lang, word, voice)
                step = max(1.05, len(audio) / SR + 0.3)
                self.voice.append((at, audio))
                words.append((at - t, at - t + step, word))
                at += step
            data["words"] = words
            length = max(length, at - t + 0.2)
        elif kind == "face" and seg.get("listen"):
            self.listen.append((t, t + seg["listen"]))
            length = max(length, seg["listen"])
        length = max(length, seg.get("min", 0.6))
        if seg.get("band") and "take" in data:
            # the band as it played in the recording: the MIDI events the jam band sent, played again
            self.sounds.append((t, take_band(data["take"], data["a"], data["a"] + length)))
        if seg.get("sound"):
            path, offset = pick(seg["sound"], lang)
            self.sounds.append((t, decode(MEDIA / path, offset, length)))
        self.items.append((t, t + length, seg, data))
        return t + length

    @staticmethod
    def span(tk, seg, lang="en"):
        def at(spec, default):
            spec = pick(spec, lang)       # a place in the recording can differ per language
            if spec is None:
                return default
            if isinstance(spec, (int, float)):
                return float(spec)
            step, off = spec
            return tk["marks"][step]["t"] + off
        end = tk["frames"][-1][1]
        return at(seg.get("from"), 0.0), min(end, at(seg.get("to"), end))

    # sound: the voice, the band underneath, ducked while he talks
    def mix(self):
        n = int((self.total + 0.5) * SR)
        voice = np.zeros(n)
        for start, a in self.voice:
            i = int(start * SR)
            voice[i:i + len(a)] += a[:max(0, n - i)]
        spec = self.spec.get("music", ("funk", ["drums", "bass", "piano", "guitar"], "saints"))
        if spec:
            style, parts, tune = spec
            music = band_audio(style, tuple(parts), tune, self.total + 0.5)[:n]
            music = np.pad(music, (0, n - len(music)))
        else:
            music = np.zeros(n)
        sounds = np.zeros(n)
        for start, a in self.sounds:
            i = int(start * SR)
            sounds[i:i + len(a)] += a[:max(0, n - i)]
        env = np.abs(voice)
        k = int(0.25 * SR)
        env = np.convolve(env, np.ones(k) / k, mode="same")
        duck = 0.30 - 0.2 * np.clip(env / 0.03, 0, 1)
        fade = np.clip(np.minimum(np.arange(n) / (0.4 * SR), (n - np.arange(n)) / (1.2 * SR)), 0, 1)
        out = voice * 1.1 + music * duck * fade * self.spec.get("music_level", 1.0) + sounds * 0.9
        out /= max(1.0, np.abs(out).max() / 0.97)
        self.voice_track = voice
        return out

    def mouth(self):
        """The face's mouth from the voice, per video frame (as the promo's visage port does)."""
        hop = SR // FPS
        v = self.voice_track
        nfr = int(self.total * FPS) + 2
        amp = np.array([np.sqrt(np.mean(v[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(v) else 0 for i in range(nfr)])
        amp = np.clip(amp / (np.percentile(amp[amp > 0], 90) + 1e-9), 0, 1.2)
        cent = np.full(nfr, 0.5)
        self.mouths = visage.mouth_frames(visage.viseme_track(amp, cent), FPS)
        self.eyes = visage.eye_track(nfr, FPS, [])

    def face(self, im, t, cx, cy, scale):
        i = min(int(t * FPS), len(self.mouths) - 1)
        listening = any(a <= t < b for a, b in self.listen)
        visage.draw(im, cx, cy, scale, self.mouths[i], self.eyes[i], 1.0 if listening else 0.0, t)

    def frame(self, t):
        item = next((it for it in self.items if it[0] <= t < it[1]), self.items[-1])
        start, end, seg, data = item
        local = t - start
        kind = seg["kind"]
        im = Image.new("RGB", (W, H), BG)
        if kind in ("take", "page"):
            pic = frame_at(data["take"], data["a"] + local * data["speed"])
            im = fit(pic)
            if seg.get("zoom"):
                z = 1 + seg["zoom"] * min(1, local / max(0.1, end - start))
                cw, ch = W / z, H / z
                fy = seg.get("focus", 0.5)
                im = im.crop((int((W - cw) / 2), int((H - ch) * fy), int((W + cw) / 2), int((H - ch) * fy + ch))).resize((W, H))
            im = darken(im)
        elif kind == "clip":
            fr = data["frames"]
            i = min(len(fr) - 1, int(local * FPS * len(fr) / (seg.get("show", seg["dur"]) * FPS)))
            pic = load(str(fr[i]))
            # portrait out of a landscape recording: a window that glides from `pan` [x0, x1]
            x0, x1 = seg.get("pan", (0.0, 1.0))
            px = x0 + (x1 - x0) * min(1, local / (end - start))
            zoom = seg.get("zoomc", 1.0)
            usable = pic.height * seg.get("crop_h", 0.89)      # leave out the video's own subtitles
            ch = usable / zoom
            cw = ch * W / H
            cx = (pic.width - cw) * px
            cy = (usable - ch) * seg.get("y", 0.0)
            crop = pic.crop((int(cx), int(cy), int(cx + cw), int(cy + ch))).resize((W, H), Image.BICUBIC)
            im = darken(crop) if seg.get("dark", True) else crop
        elif kind in ("face", "hook"):
            self.face(im, t, W / 2, seg.get("cy", 880), seg.get("scale", 1.7))
        elif kind == "langs":
            self.face(im, t, W / 2, 760, 1.45)
            word = None
            for a, b, w in data.get("words", []):
                if a <= local < b:
                    word = w
            if word:
                top_title(im, word, size=130, y=1330, color=ACCENT)
        elif kind == "end":
            self.face(im, t, W / 2, 720, 1.5)
            d = ImageDraw.Draw(im)
            stroke_text(d, (W / 2, 1180), "emkay.ai", font("Black", 120), stroke=0)
            for i, line in enumerate(pick(seg["lines"], self.lang)):
                d.text((W / 2, 1320 + i * 70), line, font=font("Medium", 50), fill=(190, 205, 225), anchor="mm")
        # words on top
        if seg.get("title") and local < seg.get("title_for", 99):
            top_title(im, pick(seg["title"], self.lang), y=seg.get("title_y", 230))
        for a, b, text in self.bubbles:
            if a <= t < b:
                bubble(im, text, y=seg.get("bubble_y", 380 if seg.get("title") else 200))
        if kind != "end":
            cap = next((c for a, b, c in self.captions if a <= t < b), None)
            if cap:
                caption(im, cap, y=seg.get("cap_y", 1500))
        if t < 0.12:      # a quick fade in
            im = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), im, t / 0.12)
        return im


_BANDS = {}


def take_band(tk, a, b):
    """What the band played between a and b seconds into a recording, cut from the whole take's band
    (so every part has the same loudness), faded a little at both ends."""
    key = str(tk["folder"])
    if key not in _BANDS:
        _BANDS[key] = whole_band(tk)
    audio = _BANDS[key][int(a * SR): int(b * SR)].copy()
    f = min(len(audio) // 4, int(0.08 * SR))
    if f:
        audio[:f] *= np.linspace(0, 1, f)
        audio[-f:] *= np.linspace(1, 0, f)
    return audio


def whole_band(tk):
    """The band through a whole recording: its ovos.midi.events at the wall-clock times they were meant
    for, less what a later ovos.midi.cancel or ovos.midi.stop took back, played by the MIDI plugin's synth."""
    import band
    w0 = tk["wall_t0"]
    events = []                                   # (seconds into the take, source, event)
    for m in tk.get("midi", []):
        d = m.get("data") or {}
        src = d.get("source", "")
        if m["type"] == "ovos.midi.events":
            at = float(d.get("at") or m["wall"])
            events += [(at - w0 + float(ev[1]), src, ev) for ev in d.get("events", [])]
        elif m["type"] == "ovos.midi.cancel":
            after = float(d.get("after") or m["wall"]) - w0
            events = [e for e in events if e[1] != src or e[0] <= after]
        elif m["type"] == "ovos.midi.stop":
            stop = m["wall"] - w0
            events = [e for e in events if e[1] != src or e[0] <= stop]
    end = tk["frames"][-1][1] + 2
    audio = band.render([(max(0.0, t), ev) for t, _, ev in events if t < end], end, sr=SR)
    audio = audio.mean(1) if audio.ndim > 1 else audio
    return audio / (np.abs(audio).max() + 1e-9) * 0.9


def decode(path, offset, seconds):
    """A stretch of a recording (mp3), mono at SR, faded at both ends."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(offset), "-t", str(seconds), "-i", str(path),
                          "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype="<f4").astype(float)
    f = min(len(a) // 4, int(0.4 * SR))
    if f:
        a[:f] *= np.linspace(0, 1, f)
        a[-f:] *= np.linspace(1, 0, f)
    return a


# -- the band -----------------------------------------------------------------------------------

def band_audio(style, parts, tune, seconds):
    key = hashlib.md5(f"{style}{parts}{tune}{seconds:.0f}".encode()).hexdigest()[:12]
    path = CACHE / "music" / f"{key}.npy"
    if path.is_file():
        return np.load(path)
    import band
    bars = int(math.ceil(seconds / band.BAR)) + 1
    events, _ = band.background(style, list(parts), tune, 2, bars)
    audio = band.render(events, seconds, sr=SR)
    audio = audio.mean(1) if audio.ndim > 1 else audio
    audio = audio / (np.abs(audio).max() + 1e-9) * 0.8
    path.parent.mkdir(parents=True, exist_ok=True)
    np.save(path, audio)
    return audio


# -- out ------------------------------------------------------------------------------------------

def build(lang, name, stills=None):
    s = Short(lang, name)
    audio = s.mix()
    s.mouth()
    target = OUT / f"emkay-{name}-{lang}.mp4"
    if stills:
        for x in stills:
            p = HERE / "cache" / f"still-{name}-{lang}-{x:g}.png"
            s.frame(x).save(p)
            print(p)
        return
    wav = CACHE / f"{name}-{lang}.wav"
    sf.write(wav, audio, SR)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest",
                           "-movflags", "+faststart", str(target)], stdin=subprocess.PIPE)
    for i in range(int(s.total * FPS)):
        ff.stdin.write(s.frame(i / FPS).tobytes())
    ff.stdin.close()
    ff.wait()
    wav.unlink()
    # a poster: a moment the short chooses
    s.frame(SHORTS[name].get("poster", 1.2)).resize((720, 1280)).save(OUT / "posters" / f"emkay-{name}-{lang}.jpg",
                                                                        quality=86)
    print(f"{target.name}: {s.total:.1f} s")


if __name__ == "__main__":
    lang = sys.argv[1]
    names = [a for a in sys.argv[2:] if not a.startswith("--")] or ORDER
    stills = None
    if "--frames" in sys.argv:
        stills = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]
        names = [n for n in names if n != sys.argv[sys.argv.index("--frames") + 1]]
    (OUT / "posters").mkdir(exist_ok=True)
    CACHE.mkdir(exist_ok=True)
    for name in names:
        build(lang, name, stills)
