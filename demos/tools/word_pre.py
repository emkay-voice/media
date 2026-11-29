import hashlib, time
import ovos_skill_karaoke.singer as _SG
_SG._dbg = []
_orig = _SG.Singer.word
def _word(self, text):
    known = text in self._words
    r = _orig(self, text)
    if not known and len(_SG._dbg) < 60:
        x, sr = r
        _SG._dbg.append((text, len(x), sr, hashlib.md5(x.tobytes()).hexdigest()[:6]))
    return r
_SG.Singer.word = _word
"patched"
