"""The music: real ovos-skill-jamband events, played offline by ovos-phal-plugin-midi's own synth.

A background is set up the way jamband's handle_background_start does it for the coach (style, parts in
order, a tune, an intro in which the band builds up, steady), then its bars are taken from Jam.bar_events
one by one - the very events it sends as ovos.midi.events - and played sample-exact by the plugin's Synth.
"""
import math

import numpy as np
from ovos_phal_plugin_midi.synth import Synth
from ovos_phal_plugin_midi.instruments import SR as SYNTH_SR
from ovos_skill_jamband import tunes as T
from ovos_skill_jamband.compose import LEADS, chords_of
from ovos_skill_jamband.jam import LEAD_CHANNEL, Jam, State, encode_change
from ovos_skill_jamband.styles import CHANNEL, PARTS, STYLES

BAR = 2.0            # 120 bpm, four beats


def background(style_name, parts, tune, intro, end_bar, own=None, volume=0.8):
    """[(seconds from bar 0, event)] for a background that plays `intro` bars, then the tune from the
    top, and ends on its last chord at bar `end_bar`."""
    style = STYLES[style_name]
    parts = [p for p in parts if p in PARTS]
    state = State(style=style, key=style.key, tempo=120, parts=parts, tempo_chosen=True)
    t = T.checked((own or {})[tune]) if tune in (own or {}) else T.every()[tune]   # as jamband takes "own"
    state.key, state.key_chosen = T.key_of(t), True
    state.melody = T.melody_of(t)
    state.chords = chords_of(t, state.melody, state.key, style.name)
    state.lead = LEADS.get(style.name, "piano")
    jam = Jam(lambda *a: None, "video", 0.0, state=state)
    jam.top, jam.quiet_until = intro, intro
    counts = [max(1, -(-(k + 1) * len(parts) // intro)) for k in range(intro)]
    state.parts = parts[:counts[0]]
    jam.script = [{"bar": k, "do": "change", "args": encode_change({"parts": parts[:counts[k]]})}
                  for k in range(1, intro) if counts[k] != counts[k - 1]]
    channels = sorted(set(CHANNEL.values()) | {LEAD_CHANNEL})
    out = [(0.0, ["cc", 0, ch, 7, round(127 * volume)]) for ch in channels]
    for bar in range(end_bar + 1):
        jam._play_script(bar)
        if bar == end_bar:
            jam.ending = True
        for ev in jam.bar_events(bar):
            out.append((bar * BAR + float(ev[1]), ev))
        jam.entering = set()
    return out, T.title_of(t, "en")


def render(events, seconds, sr=44100):
    """The events (absolute seconds) as stereo audio at `sr`."""
    synth = Synth(reverb=True)
    block = 256
    n = int(math.ceil(seconds * SYNTH_SR))
    evs = sorted(events, key=lambda e: e[0])
    out = np.zeros(n)
    i = 0
    for start in range(0, n, block):
        m = min(block, n - start)
        end = (start + m) / SYNTH_SR
        while i < len(evs) and evs[i][0] < end:
            t, ev = evs[i]
            off = min(m - 1, max(0, int(round(t * SYNTH_SR)) - start))
            kind = ev[0]
            if kind == "note":
                synth.note_on(ev[2], ev[3], max(1, min(127, int(ev[4]))), off, float(ev[5]))
            elif kind == "program":
                synth.program_change(ev[2], ev[3])
            elif kind == "cc":
                synth.control_change(ev[2], ev[3], ev[4], off)
            elif kind == "all_off":
                synth.all_off(None if ev[2] < 0 else ev[2], off)
            i += 1
        x = synth.render(m)
        out[start:start + m] = x if x.ndim == 1 else x.mean(1)
    idx = np.linspace(0, n - 1, int(n * sr / SYNTH_SR))
    y = np.interp(idx, np.arange(n), out)
    return np.stack([y, y], 1)
