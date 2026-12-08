"""The teachers short's music: ovos-skill-jamband, played offline by ovos-phal-plugin-midi's synth, built
up the way the teachers teach - piano alone ("I show you"), drums and bass join ("together"), the whole
band and a glockenspiel on the tune ("now you") - and ending on one chord."""
import numpy as np
import ovos_skill_jamband.jam as J
from ovos_skill_jamband import tunes as T
from ovos_skill_jamband.compose import chords_of
from ovos_skill_jamband.jam import LEAD_CHANNEL, Jam, State
from ovos_skill_jamband.styles import CHANNEL, STYLES
import band

J.LEAD_PROGRAM["glockenspiel"] = 9


def teachers(seconds, together, full, tempo=104, style_name="pop", tune="frere_jacques"):
    """Events (seconds, event): piano only until `together`, drums and bass from there, guitar and the
    glockenspiel from `full`; the band's ending lands at `seconds`."""
    bar = 4 * 60 / tempo
    style = STYLES[style_name]
    parts = ["drums", "bass", "piano", "guitar"]
    state = State(style=style, key=style.key, tempo=tempo, parts=parts, tempo_chosen=True)
    t = T.every()[tune]
    state.key, state.key_chosen = T.key_of(t), True
    state.melody = T.melody_of(t)
    state.chords = chords_of(t, state.melody, state.key, style.name)
    state.lead = "glockenspiel"
    jam = Jam(lambda *a: None, "video", 0.0, state=state)
    end_bar = int(seconds / bar)
    out = [(0.0, ["cc", 0, ch, 7, 100]) for ch in sorted(set(CHANNEL.values()) | {LEAD_CHANNEL})]
    for b in range(end_bar + 1):
        jam._play_script(b)
        if b == end_bar:
            jam.ending = True
        for ev in jam.bar_events(b):
            out.append((b * bar + float(ev[1]), ev))
        jam.entering = set()
    when = {CHANNEL["piano"]: 0, CHANNEL["drums"]: together, CHANNEL["bass"]: together,
            CHANNEL["guitar"]: full, LEAD_CHANNEL: full}
    keep = []
    for at, ev in out:
        if ev[0] == "note" and at < when.get(ev[2], 0) - 0.02:
            continue
        keep.append((at, ev))
    return keep, end_bar * bar


def audio(seconds, together, full, sr=44100):
    ev, last = teachers(seconds, together, full)
    a = band.render(ev, last + 4, sr=sr)
    a = a.mean(1) if a.ndim > 1 else a
    return a / (np.abs(a).max() + 1e-9) * 0.8, last
