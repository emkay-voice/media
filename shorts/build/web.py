"""Record web pages in a 9:16 phone window (or a desktop one) with a screencast: open, scroll, tap."""
import base64, json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

W, H, SCALE = 412, 732, 2.6214

def record(p, lang, folder, url, steps, desktop=False):
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=[f"--lang={lang}"])
    if desktop:
        ctx = b.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1.5, locale=lang)
    else:
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=SCALE, locale=lang,
                            is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.goto(url, wait_until="networkidle", timeout=90000)
    pg.wait_for_timeout(1500)
    folder = Path(folder); (folder / "frames").mkdir(parents=True, exist_ok=True)
    frames, wall0 = [], time.time()
    cdp = ctx.new_cdp_session(pg)
    def on_frame(params):
        cdp.send("Page.screencastFrameAck", {"sessionId": params["sessionId"]})
        path = folder / "frames" / f"{len(frames):05d}.jpg"
        path.write_bytes(base64.b64decode(params["data"]))
        frames.append([path.name, round(time.time() - wall0, 3)])
    cdp.on("Page.screencastFrame", on_frame)
    mw, mh = (1920, 1080) if desktop else (1080, 1920)
    cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 82, "maxWidth": mw, "maxHeight": mh})
    for step in steps:
        kind = step[0]
        if kind == "wait":
            pg.wait_for_timeout(int(step[1] * 1000))
        elif kind == "scroll":          # smooth scroll by px over seconds
            px, secs = step[1], step[2]
            n = int(secs * 30)
            for i in range(n):
                pg.evaluate(f"window.scrollBy(0, {px / n})")
                pg.wait_for_timeout(33)
        elif kind == "click":
            pg.evaluate(f"document.querySelector({json.dumps(step[1])}).click(); true")
        elif kind == "goto":
            pg.goto(step[1], wait_until="networkidle", timeout=90000)
    cdp.send("Page.stopScreencast")
    (folder / "take.json").write_text(json.dumps({"frames": frames}, indent=1))
    b.close()
    return len(frames)

PAGES = {
  "site":   ("https://emkay.ai/", [["wait", 2], ["scroll", 2600, 9], ["wait", 1]], False),
  "store":  ("https://store.emkay.ai/", [["wait", 2.5], ["scroll", 1800, 7], ["wait", 1],
             ["goto", "https://store.emkay.ai/?skill=ovos-skill-music-teacher"], ["wait", 3], ["scroll", 700, 4], ["wait", 1]], False),
  "andersen": ("https://store.emkay.ai/?skill=ovos-skill-andersen-tales", [["wait", 3], ["scroll", 500, 4], ["wait", 1]], False),
  "home":   ("https://emkay.ai/home/", [["wait", 2], ["scroll", 2600, 10], ["wait", 1]], False),
  "devsite": ("https://dev.emkay.ai/", [["wait", 2], ["scroll", 1800, 8], ["wait", 1]], False),
  "blocks": ("https://dev.emkay.ai/blocks/", [["wait", 2], ["scroll", 1600, 7], ["wait", 1]], False),
  "code":   ("https://dev.emkay.ai/code/", [["wait", 2], ["scroll", 1600, 7], ["wait", 1]], False),
  "blocksapp": ("https://blocks.emkay.ai/", [["wait", 6]], True),
}

if __name__ == "__main__":
    lang = sys.argv[1]; only = sys.argv[2:]
    with sync_playwright() as p:
        for name, (url, steps, desk) in PAGES.items():
            if only and name not in only: continue
            n = record(p, lang, f"takes/{lang}/{name}", url, steps, desk)
            print(name, n, "frames", flush=True)
