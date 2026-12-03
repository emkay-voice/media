"""Drive the real Emkay (app.emkay.ai) in a phone-sized 9:16 window: start it, say things,
record what the screen shows (a few frames a second) and what goes over the bus."""
import json
import time
from pathlib import Path

BUS_HOOK = """window.__bus = []; window.__midi = []; window.__t0 = performance.now();
window.emkayVisage2.subscribe("core", (raw) => { try { const m = JSON.parse(raw);
  window.__bus.push({t: (performance.now() - window.__t0) / 1000, type: m.type,
    text: (m.data && (m.data.utterance || '')) || ''});
  // what the band plays: the very MIDI events the skills send (ovos-phal-plugin-midi), to be played again
  if (m.type.startsWith("ovos.midi.") && !m.type.endsWith(".response"))
    window.__midi.push({t: (performance.now() - window.__t0) / 1000, wall: Date.now() / 1000, type: m.type, data: m.data});
  } catch (e) {} }); true"""
W, H, SCALE = 412, 732, 2.6214     # 1080 x 1919 px


class Emkay:
    def __init__(self, p, lang="en-US"):
        self.lang = lang
        self.b = p.chromium.launch(executable_path="/usr/bin/google-chrome",
                                   args=["--autoplay-policy=no-user-gesture-required", f"--lang={lang}", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream", f"--use-file-for-fake-audio-capture={Path(__file__).resolve().parent / 'silence.wav'}"])
        self.ctx = self.b.new_context(viewport={"width": W, "height": H}, device_scale_factor=SCALE,
                                      locale=lang, is_mobile=True, has_touch=True)
        self.pg = self.ctx.new_page()
        self.logs = []
        self.pg.on("console", lambda m: self.logs.append(m.text))

    def start(self, timeout=240):
        # Emkay Dev's ?lang= boots it in the language asked for (a fresh browser would start in English)
        url = "https://app.emkay.ai/" if self.lang == "en-US" else f"https://app.emkay.ai/?dev&lang={self.lang}"
        self.pg.goto(url, timeout=90000)
        self.until("document.getElementById('start') && document.getElementById('start').offsetParent !== null", timeout)
        self.pg.evaluate("document.getElementById('start').click()")
        self.until("window.emkayVisage2 && window.emkay", 60)
        self.pg.evaluate(BUS_HOOK)
        # no "DEV" badge in the films
        self.pg.add_style_tag(content=".dev-badge,#dev-badge{display:none!important}")
        self.pg.evaluate("for (const el of document.querySelectorAll('body *')) if (el.children.length === 0 && el.textContent.trim() === 'DEV') el.style.display = 'none'; true")
        # the voice and models are fetched once: wait until nothing has been said for a while
        time.sleep(12)

    def until(self, expr, timeout=60):
        t = time.time()
        while time.time() - t < timeout:
            try:
                if self.pg.evaluate(expr):
                    return True
            except Exception:
                pass
            time.sleep(0.5)
        raise TimeoutError(expr)

    def say(self, text):
        self.pg.evaluate(f"window.emkay.call('say', {{text: {json.dumps(text)}}}); true")

    def emit(self, type_, data=None):
        raw = json.dumps({"type": type_, "data": data or {}, "context": {}})
        self.pg.evaluate(f"window.emkay.call('core_send', {{raw: {json.dumps(raw)}}}); true")

    def install(self, package, timeout=400):
        n = len(self.bus())
        self.emit("ovos.pip.install", {"packages": [package]})
        t = time.time()
        while time.time() - t < timeout:
            if any(m["type"].startswith("ovos.pip.install.") for m in self.bus()[n:]):
                break
            time.sleep(2)
        time.sleep(15)          # the skill loads

    def bus(self):
        return self.pg.evaluate("window.__bus")

    def now(self):
        return self.pg.evaluate("(performance.now() - window.__t0) / 1000")

    def record(self, folder, steps):
        """Run `steps`, taking a frame every ~0.2 s. Steps: ["say", text, seconds] (seconds at most,
        less when Emkay is done talking), ["wait", s], ["js", code], ["click", css], ["tap", css]."""
        folder = Path(folder)
        (folder / "frames").mkdir(parents=True, exist_ok=True)
        import base64
        frames, marks, n0 = [], [], len(self.bus())
        midi0 = self.pg.evaluate("window.__midi.length")
        t0 = self.now()
        wall_t0 = self.pg.evaluate("Date.now() / 1000")
        wall0 = time.time()
        cdp = self.ctx.new_cdp_session(self.pg)

        def on_frame(params):
            cdp.send("Page.screencastFrameAck", {"sessionId": params["sessionId"]})
            path = folder / "frames" / f"{len(frames):05d}.jpg"
            path.write_bytes(base64.b64decode(params["data"]))
            frames.append([path.name, round(time.time() - wall0, 3)])

        cdp.on("Page.screencastFrame", on_frame)
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 82, "maxWidth": 1080,
                                          "maxHeight": 1920, "everyNthFrame": 1})

        def keep(seconds, done=None):
            end = time.time() + seconds
            while time.time() < end:
                self.pg.wait_for_timeout(150)
                if done and done():
                    break

        for step in steps:
            kind = step[0]
            marks.append({"t": round(self.now() - t0, 3), "step": step})
            if kind == "say":
                n = len(self.bus())
                self.say(step[1])

                def finished(n=n):
                    b = self.bus()[n:]
                    spoke = [m for m in b if m["type"].endswith("speak")]
                    ended = [m for m in b if m["type"] in ("ovos.audio.output.ended", "recognizer_loop:audio_output_end")]
                    return bool(spoke and ended and ended[-1]["t"] > spoke[-1]["t"]
                                and self.now() - ended[-1]["t"] > 1.2)
                keep(step[2] if len(step) > 2 else 20, finished if (len(step) < 4 or step[3] != "full") else None)
            elif kind == "wait":
                keep(step[1])
            elif kind == "js":
                self.pg.evaluate(step[1])
            elif kind == "pnav":      # the control panel (an iframe): follow one of its menu links
                fr = self.panel_frame()
                fr.evaluate(f"(document.querySelector('a[href=\"{step[1]}\"]') || {{click(){{}}}}).click(); true")
                keep(step[2] if len(step) > 2 else 3)
            elif kind == "pscroll":
                fr = self.panel_frame()
                n = int(step[2] * 20)
                for _ in range(n):
                    fr.evaluate(f"(document.querySelector('main') || document.scrollingElement).scrollBy(0, {step[1] / n}); window.scrollBy(0, {step[1] / n}); true")
                    self.pg.wait_for_timeout(50)
            elif kind in ("click", "tap"):
                self.pg.evaluate(f"document.querySelector({json.dumps(step[1])}).click(); true")
        cdp.send("Page.stopScreencast")
        cdp.detach()
        # bus times are the page's clock, frames the wall clock: both start at the take's start
        events = [dict(m, t=round(m["t"] - t0, 3)) for m in self.bus()[n0:]
                  if m["type"].endswith("speak") or m["type"] in (
                      "recognizer_loop:utterance", "ovos.audio.output.started", "ovos.audio.output.ended")]
        midi = self.pg.evaluate(f"window.__midi.slice({midi0})")
        for m in midi:
            m["t"] = round(m["t"] - t0, 3)
        (folder / "take.json").write_text(json.dumps({"frames": frames, "marks": marks, "events": events,
                                                      "midi": midi, "wall_t0": wall_t0},
                                                     ensure_ascii=False, indent=1))
        return events

    def panel_frame(self, timeout=60):
        """The control panel's frame, once it has loaded (it can take a while the first time)."""
        t = time.time()
        while time.time() - t < timeout:
            for f in self.pg.frames:
                if "/panel/" in f.url:
                    try:
                        if f.evaluate("!!document.querySelector('a[href=\"/voice\"]')"):
                            return f
                    except Exception:
                        pass
            self.pg.wait_for_timeout(300)
        raise TimeoutError("the control panel")

    def close(self):
        self.b.close()
