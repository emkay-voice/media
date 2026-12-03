import sys, time, json
from pathlib import Path
from playwright.sync_api import sync_playwright
from emkay import Emkay
from takes import TAKES, INSTALL
lang = sys.argv[1]; only = sys.argv[2:]
with sync_playwright() as p:
    e = Emkay(p, lang); e.start()
    if not only or any(t in only for t in ("dance", "music", "geo")):
        for pkg in INSTALL:
            print("install", pkg, flush=True); e.install(pkg)
    for name in (only or list(TAKES[lang])):
        steps = TAKES[lang][name]
        t = time.time()
        ev = e.record(f"takes/{lang}/{name}", steps)
        print(name, round(time.time() - t), "s", [x["text"][:70] for x in ev if x["type"].endswith("speak")][:6], flush=True)
        time.sleep(3)
    e.close()
