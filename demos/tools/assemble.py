"""Makes emkay-sings.mp4 from record.mjs' frames and sound.

The frames come at their own times (frames.json); the sound started at
marks.audio. The wait while the song is made (marks.wait_from..wait_to) is
cut down to a moment, from both the picture and the sound."""
import json
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
info = json.loads((here / "frames.json").read_text())
frames, marks = info["frames"], info["marks"]
a0 = marks["audio"] / 1000
cut_from = marks.get("wait_from", 0) / 1000 + 1.0
cut_to = marks.get("wait_to", 0) / 1000 - 0.5
cut = max(0.0, cut_to - cut_from)
end = marks["end"] / 1000

# picture: each frame shown until the next, the cut left out
lines, last = ["ffconcat version 1.0"], None
kept = []
for f, ms in frames:
    t = ms / 1000
    if cut and cut_from <= t < cut_to:
        continue
    kept.append((f, t - (cut if cut and t >= cut_to else 0)))
for (f, t), nxt in zip(kept, kept[1:] + [(None, end - cut)]):
    lines += [f"file '{here / f}'", f"duration {max(0.001, nxt[1] - t):.4f}"]
lines.append(f"file '{here / kept[-1][0]}'")
(here / "frames.txt").write_text("\n".join(lines) + "\n")
v0 = kept[0][1]   # when the picture starts (on the sound's clock: seconds after a0)

# sound: from the first frame, with the same part cut
s_from, s_to = cut_from - a0, cut_to - a0
start = v0 - a0
af = (f"[1:a]atrim=start={start:.3f}:end={s_from:.3f},asetpts=PTS-STARTPTS[a1];"
      f"[1:a]atrim=start={s_to:.3f},asetpts=PTS-STARTPTS[a2];[a1][a2]concat=n=2:v=0:a=1[a]") if cut else \
     f"[1:a]atrim=start={start:.3f},asetpts=PTS-STARTPTS[a]"
out = here / "emkay-sings.mp4"
vf = "[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2,fps=30,format=yuv420p[v]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(here / "frames.txt"),
                "-i", str(here / "audio.wav"), "-filter_complex", vf + ";" + af, "-map", "[v]", "-map", "[a]",
                "-c:v", "libopenh264", "-b:v", "3000k", "-c:a", "aac", "-b:a", "160k",
                "-shortest", str(out)], check=True)
print(out, f"(cut {cut:.0f} s of waiting)")
