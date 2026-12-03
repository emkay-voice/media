"""A Python port of the ovos-visage face (OscillateLabsLLC/ovos-visage, Apache-2.0: static/face/face.js + visemes.js),
drawn with PIL so the promo video shows the same face Emkay has.

Geometry is in visage's own 480 px wide frame; draw() maps it onto the video frame.
"""
import math
import numpy as np
from PIL import Image, ImageDraw

# --- visemes.js -----------------------------------------------------------------
REST = 4
LIP_POINTS = 9
MCX, MCY = 100, 50
SHAPES = {
    0: dict(w=46, up=5, down=30, round=0.6, smile=4),
    1: dict(w=18, up=20, down=20, round=0.5, smile=0),
    2: dict(w=22, up=17, down=17, round=0.35, smile=0),
    3: dict(w=34, up=4, down=20, round=0.7, smile=3),
    4: dict(w=56, up=0, down=0, round=1, smile=7),
    5: dict(w=34, up=11, down=11, round=0.4, smile=2),
    6: dict(w=16, up=14, down=14, round=0.5, smile=0),
}


def _lip_y(s, x, opening, sign):
    u = abs(x) / s["w"]
    bulge = max(0.0, 1 - u * u) ** s["round"]
    return MCY + sign * opening * bulge - s["smile"] * u * u


def shape_points(code):
    s = SHAPES[code]
    xs = [-s["w"] * math.cos(math.pi * i / (LIP_POINTS - 1)) for i in range(LIP_POINTS)]
    upper = [(MCX + x, _lip_y(s, x, s["up"], -1)) for x in xs]
    lower = [(MCX + x, _lip_y(s, x, s["down"], 1)) for x in reversed(xs[1:-1])]
    return np.array(upper + lower, float)


MOUTH = {c: shape_points(c) for c in SHAPES}


def catmull_closed(pts, steps=12):
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = p1 + (p2 - p0) / 6
        c2 = p2 - (p3 - p1) / 6
        for k in range(steps):
            t = k / steps
            out.append(((1 - t) ** 3) * p1 + 3 * ((1 - t) ** 2) * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * p2)
    return np.array(out)


# --- face.js --------------------------------------------------------------------
FRAME_W = 480
G = dict(eyeDx=130, eyeY=190, eyeR=57, eyeStroke=28, eyeTop=(245, 245, 245), eyeBottom=(109, 109, 109),
         mouthY=480, mouthWidth=178, mouthStroke=24)
REST_W = MOUTH[REST][:, 0].max() - MOUTH[REST][:, 0].min()
MOUTH_SCALE = G["mouthWidth"] / REST_W
FACE_CY = (119 + 492) / 2          # the rest face's vertical centre in visage's frame
EASE_MS = 45
ACCENT = (42, 163, 240)


def _eye_layer(px, sy):
    """One eye, drawn at px pixels per visage unit, squashed vertically by sy (like CSS scaleY on the eye group)."""
    r, st = G["eyeR"] * px, G["eyeStroke"] * px
    size = int(2 * (r + st)) + 4
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size / 2
    box = (c - r - st / 2, c - r - st / 2, c + r + st / 2, c + r + st / 2)
    d.ellipse(box, outline=G["eyeBottom"], width=int(round(st)))
    d.arc(box, 180, 360, fill=G["eyeTop"], width=int(round(st)))
    for x in (c - r, c + r):
        d.ellipse((x - st / 2, c - st / 2, x + st / 2, c + st / 2), fill=G["eyeTop"])
    if abs(sy - 1) > 1e-3:
        im = im.resize((size, max(2, int(size * sy))), Image.LANCZOS)
    return im


def draw(canvas, cx, cy, scale, mouth_pts, eye_sy=1.0, listening=0.0, t=0.0, ss=2):
    """Draw the face onto canvas (RGB, dark background). scale = video px per visage unit; (cx, cy) = face centre."""
    px = scale * ss
    w = int(FRAME_W * px)
    h = int(420 * px)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    oy = h / 2 - FACE_CY * px          # visage y -> layer y
    for sign in (-1, 1):
        eye = _eye_layer(px, eye_sy)
        ex = w / 2 + sign * G["eyeDx"] * px
        ey = oy + G["eyeY"] * px
        layer.alpha_composite(eye, (int(ex - eye.width / 2), int(ey - eye.height / 2)))
    d = ImageDraw.Draw(layer)
    mx = w / 2 - MCX * MOUTH_SCALE * px
    my = oy + G["mouthY"] * px - MCY * MOUTH_SCALE * px
    if listening > 0.5:
        # listening: seven accent bars pulse instead of the mouth
        for i in range(7):
            child = i + 1
            delay = 0.6 if child % 3 == 0 else (0.3 if child % 2 == 0 else 0.0)
            sc = 1.0 - 0.6 * math.cos(2 * math.pi * (t + delay) / 0.9)
            bx = mx + (61 + i * 12 + 3) * MOUTH_SCALE * px
            by = my + 50 * MOUTH_SCALE * px
            bh = 24 * sc * MOUTH_SCALE * px
            bw = 6 * MOUTH_SCALE * px
            d.rounded_rectangle((bx - bw / 2, by - bh / 2, bx + bw / 2, by + bh / 2), bw / 2, fill=ACCENT)
    else:
        curve = catmull_closed(mouth_pts)
        pts = [(mx + x * MOUTH_SCALE * px, my + y * MOUTH_SCALE * px) for x, y in curve]
        st = G["mouthStroke"] * px
        d.line(pts + [pts[0]], fill=(255, 255, 255), width=int(round(st)), joint="curve")
        for x, y in pts[::6]:
            d.ellipse((x - st / 2, y - st / 2, x + st / 2, y + st / 2), fill=(255, 255, 255))
    if ss != 1:
        layer = layer.resize((w // ss, h // ss), Image.LANCZOS)
    canvas.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)), layer)


# --- animation over a whole video -------------------------------------------------
def viseme_track(amp, cent):
    """Pick a viseme per frame from loudness and brightness of Emkay's voice."""
    codes = []
    for a, c in zip(amp, cent):
        if a < 0.12:
            codes.append(REST)
        elif a < 0.35:
            codes.append(3 if c > 0.5 else 5)
        elif a < 0.7:
            codes.append(2 if c < 0.35 else (3 if c > 0.6 else 1))
        else:
            codes.append(0 if c > 0.3 else 2)
    return codes


def mouth_frames(codes, fps):
    k = 1 - math.exp(-(1000 / fps) / EASE_MS)
    cur = MOUTH[REST].copy()
    out = []
    for c in codes:
        cur = cur + (MOUTH[c] - cur) * k
        out.append(cur.copy())
    return out


def eye_track(n, fps, squints, seed=7):
    """scaleY of the eyes per frame: blinks every 3-7 s (150 ms, 0.08) and squints (0.62) at given (start, end) s."""
    rng = np.random.default_rng(seed)
    sy = np.ones(n)
    t = rng.uniform(1.0, 3.0)
    while t * fps < n:
        a, b = int(t * fps), int((t + 0.15) * fps)
        sy[a:b] = 0.08
        t += rng.uniform(3.0, 7.0)
    for s, e in squints:
        a, b = int(s * fps), int(e * fps)
        sy[a:b] = np.minimum(sy[a:b], 0.62)
    # the CSS transition: 0.12 s ease-out
    k = 1 - math.exp(-(1 / fps) / 0.05)
    out = np.ones(n)
    cur = 1.0
    for i in range(n):
        cur += (sy[i] - cur) * k
        out[i] = cur
    return out
