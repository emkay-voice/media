"""Build one of the demos' short films (about 45 s, 1920×1080) from a folder with its script.py: Emkay's
voice and face, the jam band underneath, the pictures in shots/, logos in logos/ popping in as they are named.

usage: python film/build.py <folder> [--frames t1,t2,...]   (frames = a few test stills only)
       e.g. python film/build.py home-brands, python film/build.py games

The script says what is said and shown (ITEMS), and FINAL (the mp4 in demos/), MUSIC (style, parts, tune),
LOGO (the end card's logo), LOGOS (the grid), and if it likes COLS, ACCENT and LEVEL (the music's level).

It borrows the promo's port of the ovos-visage face (../../../promo/build/visage.py) and the shorts'
band (../../../shorts/build/band.py: ovos-skill-jamband's own events, played by ovos-phal-plugin-midi's
synth). Fonts: the Inter OTFs in $FONTS (default /usr/share/fonts/opentype/inter); voices: Piper's
en_GB-alan-low in $VOICES (default voices/); an ffmpeg with libx264 in $FFMPEG.
"""
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

TOOL = Path(__file__).resolve().parent
MEDIA = TOOL.parents[2]
if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
    sys.exit(__doc__)
HERE = (Path.cwd() / sys.argv[1]).resolve()
VOICES = Path(os.environ.get("VOICES", "voices")).resolve()
sys.path[:0] = [str(HERE), str(MEDIA / "promo" / "build"), str(MEDIA / "shorts" / "build")]
import script as SCRIPT  # noqa: E402
import visage  # noqa: E402

os.chdir(HERE)
OUT = HERE / "build"
(OUT / "vo").mkdir(parents=True, exist_ok=True)
FONTS = Path(os.environ.get("FONTS", "/usr/share/fonts/opentype/inter"))
VOICE = VOICES / "en_GB-alan-low.onnx"
FINAL = MEDIA / "demos" / SCRIPT.FINAL
FFMPEG = os.environ.get("FFMPEG", "ffmpeg")       # one with libx264
SR, LS, FPS = 44100, "1.04", 30
W, H = 1920, 1080

BG = (5, 7, 10)
INK = (255, 255, 255)
MUTED = (138, 150, 168)
ACCENT = getattr(SCRIPT, "ACCENT", (34, 167, 240))     # Emkay Home's accent, as its control panel has it
CARD = (20, 27, 36)
LINE = (35, 44, 56)
MONO = os.environ.get("MONO", "/usr/share/fonts/google-noto-vf/NotoSansMono[wght].ttf")
MUSIC = SCRIPT.MUSIC
LEVEL = getattr(SCRIPT, "LEVEL", 0.26)


def font(weight, size):
    return ImageFont.truetype(str(FONTS / f"Inter-{weight}.otf"), size)


# ---------------------------------------------------------------- voice
def synth(text):
    key = hashlib.md5((str(VOICE) + LS + text).encode()).hexdigest()[:12]
    path = OUT / "vo" / f"{key}.wav"
    if not path.exists():
        subprocess.run([sys.executable, "-m", "piper", "-m", str(VOICE), "--length-scale", LS, "-f", str(path)],
                       input=text.encode(), check=True, capture_output=True)
    a, sr = sf.read(path)
    if a.ndim > 1:
        a = a.mean(1)
    nz = np.where(np.abs(a) > 0.01)[0]       # Piper's own silence off, so the pauses are ours
    if len(nz):
        a = a[max(0, nz[0] - int(0.02 * sr)): nz[-1] + int(0.06 * sr)]
    idx = np.linspace(0, len(a) - 1, int(len(a) * SR / sr))
    return np.interp(idx, np.arange(len(a)), a)


def speak(text):
    """Sentence by sentence, with real pauses between them."""
    parts = re.split(r"([.?!:])\s+", text.strip() + " ")
    chunks = [((parts[i] + parts[i + 1]).strip(), 0.42) for i in range(0, len(parts) - 1, 2)]
    if len(parts) % 2 and parts[-1].strip():
        chunks.append((parts[-1].strip(), 0.42))
    out = []
    for j, (c, p) in enumerate(chunks):
        if re.search(r"\w", c):
            out.append(synth(c))
            if j < len(chunks) - 1:
                out.append(np.zeros(int(p * SR)))
    return np.concatenate(out)


# ---------------------------------------------------------------- timeline
def layout():
    t, items, reveals, shown = 0.3, [], [], 0
    for it in SCRIPT.ITEMS:
        rec = dict(it)
        rec["start"] = t
        t += it.get("pre", 0.0)
        if it.get("t"):
            rec["audio"] = speak(SCRIPT.tts(it["t"]))
            rec["vstart"] = t
            t += len(rec["audio"]) / SR
            rec["vend"] = t
        else:
            t += it.get("dur", 2.0)
        if "reveal" in it and it["reveal"] > shown:
            # the logos come as their names are said, spread over the line
            span = (rec["vend"] - rec["vstart"]) * 0.85
            n = it["reveal"] - shown
            for j in range(n):
                reveals.append(rec["vstart"] + span * (j + 0.35) / n)
            shown = it["reveal"]
        t += it.get("gap", 0.45)
        rec["end"] = t
        items.append(rec)
    return items, reveals, t


# ---------------------------------------------------------------- sound
def music(seconds):
    key = hashlib.md5(f"{MUSIC}{seconds:.1f}".encode()).hexdigest()[:12]
    path = OUT / f"band-{key}.npy"
    if path.exists():
        return np.load(path)
    import band
    style, parts, tune = MUSIC
    bars = int(math.ceil(seconds / band.BAR)) + 1
    events, _ = band.background(style, list(parts), tune, 4, bars)   # four bars in which the band builds up
    audio = band.render(events, seconds, sr=SR)
    audio = audio / (np.abs(audio).max() + 1e-9) * 0.85
    np.save(path, audio)
    return audio


def mix(items, total):
    n = int((total + 0.5) * SR)
    voice = np.zeros(n)
    speaking = np.zeros(n, bool)
    for it in items:
        if "audio" in it:
            a = int(it["vstart"] * SR)
            seg = it["audio"][: n - a]
            voice[a:a + len(seg)] += seg
            speaking[a:a + len(seg)] = True
    m = music(total + 0.5)[:n]
    mus = np.zeros((n, 2))
    mus[: len(m)] = m
    # real background music: low, and the same under Emkay's voice as between his lines
    env = np.full(n, LEVEL)
    for it in items:
        if it.get("end"):
            env[int(it["start"] * SR):] = LEVEL * 1.55
    k = int(0.25 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    fade = int(2.5 * SR)
    env[-fade:] *= np.linspace(1, 0, fade)
    out = mus * env[:, None] + np.repeat(voice[:, None], 2, 1) * 1.15
    out /= max(1.0, np.abs(out).max() / 0.97)
    sf.write(OUT / "mix.wav", out, SR)
    # the mouth: how loud and how bright the voice is, per frame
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
_cache = {}


def load(path, mode="RGB"):
    key = (path, mode)
    if key not in _cache:
        if len(_cache) > 24:
            _cache.pop(next(iter(_cache)))
        _cache[key] = Image.open(path).convert(mode)
    return _cache[key]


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
    return im.transform((W, H), Image.EXTENT, (px, py, px + pw, py + ph), Image.BICUBIC)


def fill(path):
    """A picture filling the frame: cut to 16:9 around its middle."""
    im = load(path)
    iw, ih = im.size
    ph = iw * 9 / 16
    return im.transform((W, H), Image.EXTENT, (0, (ih - ph) / 2, iw, (ih + ph) / 2), Image.BICUBIC)


def face_at(im, t, cx, cy, scale):
    i = min(int(round(t * FPS)), len(ANIM["mouth"]) - 1)
    visage.draw(im, cx, cy, scale, ANIM["mouth"][i], ANIM["eyes"][i], ANIM["listen"][i], t)


def paste_logo(im, path, cx, cy, size):
    lg = load(path, "RGBA").resize((size, size), Image.LANCZOS)
    im.paste(lg, (int(cx - size / 2), int(cy - size / 2)), lg)


def draw_card(o, t):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    y = 300
    if o.get("logo"):
        paste_logo(im, SCRIPT.LOGO, W / 2, 290, 240)
        y = 450
    if o.get("title"):
        d.text((W / 2, y), o["title"], font=font("Light", 120), fill=INK, anchor="ma")
        y += 170
    for i, line in enumerate(o.get("sub", [])):
        d.text((W / 2, y), line, font=font("Regular" if i else "Medium", 46 if not i else 38),
               fill=ACCENT if i == 0 else MUTED, anchor="ma")
        y += 70
    if o.get("code"):
        # a line to type, as in a terminal
        f = ImageFont.truetype(MONO, 52)
        tw = d.textlength("$ " + o["code"], font=f)
        x0, y0 = W / 2 - tw / 2 - 60, y + 20
        d.rounded_rectangle((x0, y0, W - x0, y0 + 130), 24, fill=CARD, outline=LINE, width=3)
        d.text((x0 + 60, y0 + 65), "$ ", font=f, fill=MUTED, anchor="lm")
        d.text((x0 + 60 + d.textlength("$ ", font=f), y0 + 65), o["code"], font=f, fill=INK, anchor="lm")
    return im


def draw_cols(o):
    """Two lists side by side, e.g. what is shared and what is kept: (title, [lines]) each."""
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    for k, (title, lines) in enumerate((o["left"], o["right"])):
        x0 = 140 + k * 860
        d.rounded_rectangle((x0, 140, x0 + 780, 860), 30, fill=CARD, outline=ACCENT if k == 0 else LINE, width=3)
        d.text((x0 + 60, 200), title, font=font("Medium", 54), fill=ACCENT if k == 0 else MUTED, anchor="la")
        for i, line in enumerate(lines):
            y = 330 + i * 100
            d.ellipse((x0 + 62, y + 14, x0 + 82, y + 34), fill=ACCENT if k == 0 else MUTED)
            d.text((x0 + 110, y), line, font=font("Regular", 44), fill=INK, anchor="la")
    return im


def tag(im, text):
    """Which device we are at: a small label at the top left."""
    d = ImageDraw.Draw(im, "RGBA")
    f = font("Medium", 40)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle((60, 50, 60 + tw + 64, 120), 35, fill=(20, 27, 36, 230), outline=ACCENT, width=3)
    d.text((92, 85), text, font=f, fill=INK, anchor="lm")


def pop(x):
    """0 → 1 with a little overshoot, in 0.3 s."""
    x = min(max(x / 0.3, 0), 1)
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2 if x < 1 else 1.0


def draw_icons(t):
    """Many icons without names, as on a store's front page, popping in as they are named."""
    im = Image.new("RGB", (W, H), BG)
    cols = SCRIPT.COLS
    size, gap = 170, 30
    rows = -(-len(SCRIPT.LOGOS) // cols)
    x0 = (W - (cols * size + (cols - 1) * gap)) / 2 + size / 2
    y0 = (920 - (rows * size + (rows - 1) * gap)) / 2 + size / 2
    for i, (slug, _) in enumerate(SCRIPT.LOGOS):
        at = REVEALS[i] if i < len(REVEALS) else 1e9
        if t < at:
            continue
        r, c = divmod(i, cols)
        paste_logo(im, f"logos/{slug}.png", x0 + c * (size + gap), y0 + r * (size + gap), max(1, int(size * pop(t - at))))
    return im


def draw_logos(t):
    if getattr(SCRIPT, "ICONS_ONLY", False):
        return draw_icons(t)
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im, "RGBA")
    cols = getattr(SCRIPT, "COLS", 3)
    gx, gy, th = 36, 34, 190
    tw = min(470, (W - 120 - (cols - 1) * gx) // cols)
    x0 = (W - (cols * tw + (cols - 1) * gx)) / 2
    y0 = 110
    f = font("Medium", 38 if cols <= 3 else 34)
    for i, (slug, name) in enumerate(SCRIPT.LOGOS):
        at = REVEALS[i] if i < len(REVEALS) else 1e9
        if t < at:
            continue
        s = pop(t - at)
        r, c = divmod(i, cols)
        cx, cy = x0 + c * (tw + gx) + tw / 2, y0 + r * (th + gy) + th / 2
        w2, h2 = tw / 2 * s, th / 2 * s
        d.rounded_rectangle((cx - w2, cy - h2, cx + w2, cy + h2), int(26 * s), fill=CARD,
                            outline=ACCENT if t - at < 0.6 else LINE, width=3)
        if s > 0.6:
            ls = int(120 * s)
            lx = cx - w2 + 30 + ls / 2
            if getattr(SCRIPT, "LOGO_BACKING", True):
                d.rounded_rectangle((lx - ls / 2 - 8, cy - ls / 2 - 8, lx + ls / 2 + 8, cy + ls / 2 + 8), 22,
                                    fill=(246, 248, 251))
            paste_logo(im, f"logos/{slug}.png", lx, cy, ls)
            d.text((lx + ls / 2 + 34, cy), name, font=f, fill=INK, anchor="lm")
    return im


def bubble(im, text):
    d = ImageDraw.Draw(im, "RGBA")
    f = font("Medium", 46)
    tw = d.textlength(text, font=f)
    x0, y0 = W / 2 - tw / 2 - 50, 80
    d.rounded_rectangle((x0, y0, x0 + tw + 100, y0 + 100), 50, fill=(255, 255, 255, 240))
    d.polygon([(W / 2 - 20, y0 + 98), (W / 2 + 20, y0 + 98), (W / 2, y0 + 128)], fill=(255, 255, 255, 240))
    d.text((W / 2, y0 + 50), text, font=f, fill=(15, 18, 25), anchor="mm")
    d.text((x0 + 30, y0 - 46), SCRIPT.YOU, font=font("Medium", 30), fill=(200, 210, 225))


def wrap(text, f, d, maxw):
    lines, cur = [], ""
    for w_ in text.split():
        nxt = (cur + " " + w_).strip()
        if d.textlength(nxt, font=f) > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = nxt
    return lines + [cur]


def subtitle(im, text, top=False):
    """At the bottom – or at the top, where the picture has something to read at the bottom."""
    d = ImageDraw.Draw(im, "RGBA")
    f = font("Medium", 42)
    lines = wrap(text, f, d, 1500)
    lh, bh = 56, 56 * len(lines) + 30
    y0 = 50 if top else H - 64 - bh
    bw = max(d.textlength(line, font=f) for line in lines) + 70
    d.rounded_rectangle((W / 2 - bw / 2, y0, W / 2 + bw / 2, y0 + bh), 22, fill=(0, 0, 0, 185))
    for i, line in enumerate(lines):
        d.text((W / 2, y0 + 15 + i * lh), line, font=f, fill=INK, anchor="ma")


def shot_frame(sh, t):
    kind = sh["shot"][0]
    u = (t - sh["start"]) / max(0.1, sh["end"] - sh["start"])
    if kind == "img":
        it = sh["item"]
        if it.get("after") and "vstart" in it and t >= it["vstart"] + it["cut"]:
            a = ken_burns(*it["after"][1:], u)
            k = (t - it["vstart"] - it["cut"]) / 0.25
            return a if k >= 1 else Image.blend(ken_burns(*sh["shot"][1:], u), a, ease(k))
        return ken_burns(*sh["shot"][1:], u)
    if kind == "face":
        im = Image.new("RGB", (W, H), BG)
        o = sh["shot"][1]
        face_at(im, t, W / 2, o.get("cy", 560), o.get("scale", 1.4))
        if o.get("url"):
            ImageDraw.Draw(im).text((W / 2, 790), o["url"], font=font("Light", 76), fill=ACCENT, anchor="ma")
        return im
    if kind == "logos":
        return draw_logos(t)
    if kind == "cols":
        return draw_cols(sh["shot"][1])
    if kind == "seq":
        # pictures one after another, `step` seconds each, the last one stays
        _, paths, step = sh["shot"]
        k = (t - sh["start"]) / step
        j = min(int(k), len(paths) - 1)
        im = fill(paths[j])
        if j + 1 < len(paths) and k - j > 0.85:
            im = Image.blend(im, fill(paths[j + 1]), ease((k - j - 0.85) / 0.15))
        return im
    return draw_card(sh["shot"][1], t)


def build_plan(items):
    shots = []
    for it in items:
        if it.get("shot"):
            if shots:
                shots[-1]["end"] = it["start"]
            shots.append(dict(shot=it["shot"], start=it["start"], item=it))
    shots[-1]["end"] = items[-1]["end"]
    return shots


XF = 0.35
PLAN = None
ANIM = {}
REVEALS = []


def frame(i):
    shots, items = PLAN
    t = i / FPS
    k = max([j for j, s in enumerate(shots) if s["start"] <= t + 1e-9] or [0])
    sh = shots[k]
    im = shot_frame(sh, t)
    if k > 0 and t - sh["start"] < XF:
        im = Image.blend(shot_frame(shots[k - 1], t), im, ease((t - sh["start"]) / XF))
    if sh["item"].get("tag"):
        tag(im, sh["item"]["tag"])
    spoken = [it for it in items if it.get("t")]
    for it in items:
        if it.get("cap") and it["start"] <= t < it["end"]:
            bubble(im, it["cap"])
    for j, it in enumerate(spoken):
        until = it["vend"] + 0.3
        if j + 1 < len(spoken):
            until = min(until, spoken[j + 1]["vstart"] - 0.1)
        if it["vstart"] - 0.1 <= t < until:
            subtitle(im, it["t"], it.get("sub_top", False))
    return im


def render_part(args):
    a, b, path = args
    tmp = path.replace(".mp4", ".part.mp4")
    p = subprocess.Popen([FFMPEG, "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, path)
    return path


def main():
    global PLAN, REVEALS
    items, REVEALS, total = layout()
    amp, cent = mix(items, total)
    n = len(amp)
    listen = np.zeros(n)
    for it in items:
        if it.get("listen"):
            listen[int(it["start"] * FPS):int((it["end"] - 0.2) * FPS)] = 1
    squints = [(it["end"] - 0.4, it["end"]) for it in items if it.get("listen")]
    ANIM["mouth"] = visage.mouth_frames(visage.viseme_track(amp, cent), FPS)
    ANIM["eyes"] = visage.eye_track(n, FPS, squints)
    ANIM["listen"] = listen
    PLAN = (build_plan(items), items)
    json.dump([dict(t=it.get("t"), start=round(it["start"], 2), end=round(it["end"], 2)) for it in items],
              open(OUT / "timeline.json", "w"), indent=1)
    print(f"total {total:.1f} s, {len(PLAN[0])} shots")
    if "--frames" in sys.argv:
        for ts in sys.argv[sys.argv.index("--frames") + 1].split(","):
            frame(int(float(ts) * FPS)).save(OUT / f"test-{ts}.jpg", quality=88)
        return
    nfr = int(total * FPS)
    parts = 8
    bounds = [(nfr * i // parts, nfr * (i + 1) // parts, str(OUT / f"p{i:02d}.mp4")) for i in range(parts)]
    # the pictures in parts; a part already made is kept (delete build/p*.mp4 after changing the pictures)
    todo = [b for b in bounds if not os.path.exists(b[2])]
    with Pool(max(1, (os.cpu_count() or 2) // 2)) as pool:
        for pth in pool.imap_unordered(render_part, todo):
            print("done", pth, flush=True)
    (OUT / "parts.txt").write_text("".join(f"file '{p}'\n" for _, _, p in bounds))
    subprocess.run([FFMPEG, "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(OUT / "parts.txt"),
                    "-c", "copy", str(OUT / "video.mp4")], check=True)
    subprocess.run([FFMPEG, "-loglevel", "error", "-y", "-i", str(OUT / "video.mp4"), "-i", str(OUT / "mix.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "24", "-preset", "slow",
                    "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(FINAL)], check=True)
    print("final", FINAL)


if __name__ == "__main__":
    main()
