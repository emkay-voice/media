import gc, traceback, time
import ovos_skill_jamband as J
import ovos_skill_jamband.listen as L
LOGS = []
J._dbg = LOGS
_hear = L.Listen.hear
def hear(self, *a, **k):
    LOGS.append(("hear start", time.time()))
    try:
        r = _hear(self, *a, **k)
        LOGS.append(("hear done", repr(r)[:300]))
        return r
    except Exception:
        LOGS.append(("hear failed", traceback.format_exc()[-800:]))
        raise
L.Listen.hear = hear
J.Listen.hear = hear
_hm = J.JamBandSkill._hear_melody
def hm(self):
    LOGS.append(("hear_melody", self.listening, bool(self.jam)))
    try:
        return _hm(self)
    except Exception:
        LOGS.append(("hear_melody failed", traceback.format_exc()[-1200:]))
        raise
J.JamBandSkill._hear_melody = hm
"patched"
