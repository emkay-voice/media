"""The teachers short: Emkay's teachers, recorded live from their demos, in 9:16, in Danish and English.

    python teach_short.py da            # media/shorts/emkay-teachers-da.mp4
    python teach_short.py da --frames 1,8,20

Built with build.py's Short; the music is teach_band.py (piano -> drums and bass -> the whole band with a
glockenspiel, ending on one chord under the end card)."""
import sys
import numpy as np
import build
import teach_band
from build import Short, SR, pick

T = lambda da, en: {"da": da, "en": en}

SEGMENTS = [
  {"kind": "hook", "title": T("Emkay har fået lærere", "Emkay has teachers now"),
   "say": T("Hej! Jeg er blevet lærer. Faktisk ni lærere.", "Hi! I've become a teacher. Nine teachers, in fact.")},
  {"kind": "take", "take": "hw", "from": {"da": 16.6, "en": 18.5}, "to": {"da": 36.3, "en": 40.1},
   "title": T("Jeg viser dig", "I show you"), "ask": T("Hvordan regner man 47 plus 38?", "How do you work out 47 plus 38?"),
   "bubble": 2.6, "say": T("Spørg om lektien, så viser jeg, hvordan man regner. Trin for trin.",
                           "Ask about your homework, and I'll show you how. Step by step.")},
  {"kind": "take", "take": "hw", "emkay": True, "music": "together", "from": {"da": 36.4, "en": 40.2},
   "to": {"da": 40.5, "en": 44.2}, "title": T("Vi gør det sammen", "We do it together")},
  {"kind": "take", "take": "math", "from": {"da": 351, "en": 398}, "to": {"da": 366, "en": 418},
   "title": T("Du prøver selv", "Now you try"),
   "say": T("Plus i opstilling, med enere og tiere på plads.", "Column subtraction, borrowing a ten when it won't go.")},
  {"kind": "take", "take": "read", "music": "full", "from": {"da": 29, "en": 34}, "to": {"da": 37.5, "en": 43},
   "title": T("Læsning", "Reading"), "say": T("Læsning: rim, klap og lyde.", "Reading: rhymes, claps and sounds.")},
  {"kind": "take", "take": "lang", "from": {"da": 37, "en": 36.6}, "to": {"da": 46, "en": 45},
   "title": T("Sprog", "Languages"), "say": T("Sprog og gloser.", "Languages and words.")},
  {"kind": "take", "take": "code", "from": {"da": 13, "en": 33}, "to": {"da": 25, "en": 41},
   "title": T("Programmering", "Coding"), "say": T("Programmering, fra blokke til Python.", "Coding, from blocks to Python.")},
  {"kind": "take", "take": "copy", "from": {"da": 37, "en": 45.5}, "to": {"da": 46, "en": 53},
   "title": T("Ophavsret", "Copyright"), "say": T("Ophavsret: må jeg låne, kopiere eller dele?", "Copyright: may I borrow, copy or share?")},
  {"kind": "take", "take": "rel", "from": {"da": 21, "en": 16}, "to": {"da": 30, "en": 25},
   "title": T("Religion", "Religion"), "say": T("Religioner, side om side.", "Religions, side by side.")},
  {"kind": "take", "take": "rights", "from": {"da": 114.5, "en": 118}, "to": {"da": 124, "en": 128},
   "title": T("Børns rettigheder", "Children's rights"), "say": T("Børns rettigheder.", "Children's rights.")},
  {"kind": "take", "take": "brain", "from": {"da": 18, "en": 18}, "to": {"da": 27, "en": 27},
   "title": T("Mig og min hjerne", "Me and my brain"), "say": T("Hvordan hjernen virker.", "How your brain works.")},
  {"kind": "take", "take": "ai", "from": {"da": 37.4, "en": 41.8}, "to": {"da": 47, "en": 51},
   "title": T("Sådan virker AI", "How AI works"), "say": T("Og hvordan sådan en som mig virker.", "And how someone like me works.")},
  {"kind": "take", "take": "panel", "from": {"da": 12, "en": 16.3}, "to": {"da": 26, "en": 26},
   "title": T("Til forældrene", "For parents"),
   "say": T("Forældre følger med i kontrolpanelet, og kan hente det hele som PDF.",
            "Parents follow along in the control panel, and can download it all as a PDF.")},
  {"kind": "face", "title": T("Det bliver hjemme", "It stays at home"),
   "say": T("Ingen konto. Intet sendes væk. Det, dit barn siger, bliver hjemme.",
            "No account. Nothing is sent away. What your child says stays at home.")},
  {"kind": "hook", "title": T("Prøv mig: emkay.ai", "Try me: emkay.ai"),
   "say": T("På vej på fjorten sprog. Frit og åbent, alt ligger på GitHub.",
            "Coming in fourteen languages. Free and open, it's all on GitHub.")},
]
build.SHORTS["teachers"] = {"music": None, "poster": 9.0, "segments": SEGMENTS}


class TeachShort(Short):
    def mix(self):
        n = int((self.total + 0.5) * SR)
        voice = np.zeros(n)
        for start, a in self.voice:
            i = int(start * SR)
            voice[i:i + len(a)] += a[:max(0, n - i)]
        at = {seg.get("music"): s for s, e, seg, d in self.items if seg.get("music")}
        end_start = self.items[-1][0]
        music, last = teach_band.audio(end_start + 0.3, at.get("together", 8), at.get("full", 16), sr=SR)
        music = np.pad(music, (0, max(0, n - len(music))))[:n]
        env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
        duck = 0.34 - 0.2 * np.clip(env / 0.03, 0, 1)
        fade = np.clip((n - np.arange(n)) / (0.6 * SR), 0, 1)
        out = voice * 1.1 + music * duck * fade
        out /= max(1.0, np.abs(out).max() / 0.97)
        self.voice_track = voice
        return out


build.Short = TeachShort

if __name__ == "__main__":
    lang = sys.argv[1]
    stills = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")] if "--frames" in sys.argv else None
    (build.OUT / "posters").mkdir(parents=True, exist_ok=True)
    build.CACHE.mkdir(exist_ok=True)
    build.build(lang, "teachers", stills)
