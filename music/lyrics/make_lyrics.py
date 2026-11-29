"""Write the lyrics of Emkay's songs as readable Markdown, one file per song.

    python3 music/lyrics/make_lyrics.py ~/WORK/ovos-skill-karaoke

The source is ovos-skill-karaoke's songbook (tools/songs/): the English text is in
<song>.abc and every other language in <song>.<lang>.lyrics, written as ABC lyrics
("w:" lines with syllables split by "-"), with "%%say" for the lines Emkay speaks.
Run it again when the songs change there.
"""
import re
import sys
from pathlib import Path

SONGS = ["hey_emkay", "emkay_swing", "emkay_tango", "emkay_rock", "offline_island",
         "goodnight_emkay", "daisy_bell", "jingle_bells", "jerusalem"]
NAMES = {"en": "English", "da": "Dansk", "de": "Deutsch", "nl": "Nederlands", "fr": "Français",
         "es": "Español", "it": "Italiano", "pt": "Português", "ca": "Català", "gl": "Galego",
         "eu": "Euskara"}
ORDER = list(NAMES)
SPOKEN = {"en": "spoken", "da": "talt"}


def words(line):
    """'Hey hey, my name is Em-kay' -> 'Hey hey, my name is Emkay'."""
    text = re.sub(r"(?<=\S)-(?=\S)", "", line)
    return re.sub(r"[_*]", "", text).replace("~", " ").strip()


def read(path):
    title, said, sung = None, [], []
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw.startswith("T:") and title is None:
            title = raw[2:].strip()
        elif raw.startswith("%%say"):
            said.append(re.sub(r"^%%say\s+(\d+(\.\d+)?\s+)?", "", raw).strip())
        elif raw.startswith("w:"):
            sung.append(words(raw[2:]))
    return title, said, sung


def block(lang, title, said, sung):
    out = [f"## {NAMES[lang]}: {title}", ""]
    tag = SPOKEN.get(lang, "spoken")
    for line in said:
        out.append(f"*({tag})* {line}  ")
    if said:
        out.append("")
    for line in sung:
        out.append(line + "  ")
    return out + [""]


def main(repo):
    src = Path(repo).expanduser() / "tools" / "songs"
    here = Path(__file__).parent
    for song in SONGS:
        versions = {"en": read(src / f"{song}.abc")}
        for f in sorted(src.glob(f"{song}.*.lyrics")):
            versions[f.name.split(".")[1]] = read(f)
        title = versions["en"][0]
        lines = [f"# {title}", "",
                 "From the songbook of [ovos-skill-karaoke](https://github.com/emkay-voice/ovos-skill-karaoke). "
                 "Lines marked *spoken* (*talt*) are said in Emkay's normal voice.", ""]
        for lang in sorted(versions, key=ORDER.index):
            lines += block(lang, *versions[lang])
        (here / f"{song.replace('_', '-')}.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
        print(song, ", ".join(sorted(versions, key=ORDER.index)))


if __name__ == "__main__":
    main(sys.argv[1])
