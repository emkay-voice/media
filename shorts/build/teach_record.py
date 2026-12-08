import sys, time
from playwright.sync_api import sync_playwright
from emkay import Emkay
from teach_takes import TAKES, PKGS, REDO
if "--en" in sys.argv: sys.argv.remove("--en"); from teach_takes import EN as TAKES
if "--en2" in sys.argv: sys.argv.remove("--en2"); from teach_takes import EN2 as TAKES; PKGS = ["ovos-skill-language-teacher"]
if "--en3" in sys.argv: sys.argv.remove("--en3"); from teach_takes import EN3 as TAKES; PKGS = ["ovos-skill-math-teacher"]
if "--redo" in sys.argv: sys.argv.remove("--redo"); TAKES = REDO
if "--redo2" in sys.argv:
    sys.argv.remove("--redo2"); from teach_takes import REDO2; TAKES = REDO2; PKGS = ["ovos-skill-language-teacher", "git+https://github.com/emkay-voice/ovos-skill-religion-teacher"]
lang = sys.argv[1]; only = sys.argv[2:]
with sync_playwright() as p:
    e = Emkay(p, lang); e.start()
    for pkg in PKGS:
        t = time.time(); e.install(pkg); print("install", pkg, round(time.time() - t), flush=True)
        print("\n".join(l[:300] for l in e.logs if ("religion" in l.lower() or "language-teacher" in l.lower()) and ("ERROR" in l or "rror" in l))[-3000:], flush=True)
    time.sleep(90)
    for name in (only or list(TAKES[lang])):
        t = time.time()
        ev = e.record(f"takes/{lang}/{name}", TAKES[lang][name])
        print(name, round(time.time() - t), "s", [x["text"][:60] for x in ev if x["type"].endswith("speak")][:5], flush=True)
        time.sleep(3)
        print("\n".join(l[:200] for l in e.logs if "ERROR" in l or "Traceback" in l)[-1500:], flush=True); e.logs.clear()
    e.close()
