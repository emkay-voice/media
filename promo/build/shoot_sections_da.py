"""Take 16:9 crops of the Emkay sites around named headings, at high resolution."""
import asyncio
from playwright.async_api import async_playwright

DSF = 2.25
# name, url, text to anchor on (None = top of page), css width of the crop, px above anchor
SHOTS = [
    ("site_hero", "https://emkay.ai/", None, 1280, 0),
    ("site_hvad", "https://emkay.ai/", "Hvad det er", 900, 40),
    ("site_brug", "https://emkay.ai/", "Brug det, du allerede har", 900, 40),
    ("site_privat", "https://emkay.ai/", "Privatliv fra starten", 900, 40),
    ("site_netlog", "https://emkay.ai/", "En netværkslog, du kan læse", 640, 60),
    ("site_faar", "https://emkay.ai/", "Det får du", 900, 40),
    ("site_skills", "https://emkay.ai/", "Skills lavet til Emkay", 900, 40),
    ("site_ha", "https://emkay.ai/", "Virker med Home Assistant", 900, 40),
    ("site_homesec", "https://emkay.ai/", "Emkay Home – til hele huset", 900, 40),
    ("site_devsec", "https://emkay.ai/", "Emkay Dev – Lav din egen skill", 900, 40),
    ("home_hero", "https://emkay.ai/home/", None, 1280, 0),
    ("home_hvad", "https://emkay.ai/home/", "Hvad det er", 900, 40),
    ("kiosk_hero", "https://emkay.ai/kiosk/", None, 1280, 0),
    ("capsule_hero", "https://emkay.ai/capsule/", None, 1280, 0),
    ("dev_hero", "https://dev.emkay.ai/", None, 1280, 0),
    ("dev_more", "https://dev.emkay.ai/", "Den samme skill, begge veje", 900, 300),
    ("devblocks_hero", "https://dev.emkay.ai/blocks/", None, 1280, 0),
    ("devblocks_ex", "https://dev.emkay.ai/blocks/", "Eksempler", 900, 40),
    ("devcode_hero", "https://dev.emkay.ai/code/", None, 1280, 0),
    ("devcode_how", "https://dev.emkay.ai/code/", "Sådan virker det", 900, 40),
    ("devcode_help", "https://dev.emkay.ai/code/", "Hjælp", 900, 40),
    ("gallery_hero", "https://dev.emkay.ai/gallery/", None, 1280, 0),
    ("store_hero", "https://store.emkay.ai/", None, 1280, 0),
    ("store_music", "https://store.emkay.ai/", "Musik og medier", 1000, 40),
    ("store_smart", "https://store.emkay.ai/", "Smart home", 1000, 40),
]


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        cache = {}
        for name, url, text, w, above in SHOTS:
            if url not in cache:
                ctx = await b.new_context(viewport={"width": 1280, "height": 720},
                                          device_scale_factor=DSF, locale="da-DK")
                p = await ctx.new_page()
                try:
                    await p.goto(url, wait_until="networkidle", timeout=60000)
                except Exception as e:
                    print(url, e)
                await p.wait_for_timeout(2500)
                # scroll through so lazy content appears
                hgt = await p.evaluate("document.body.scrollHeight")
                for y in range(0, hgt, 600):
                    await p.evaluate(f"window.scrollTo(0,{y})")
                    await p.wait_for_timeout(120)
                await p.evaluate("window.scrollTo(0,0)")
                await p.wait_for_timeout(500)
                cache[url] = p
            p = cache[url]
            h = w * 9 / 16
            if text is None:
                x, y = 0, 0
            else:
                loc = p.get_by_text(text, exact=True).first
                try:
                    bb = await loc.bounding_box(timeout=5000)
                except Exception:
                    bb = None
                if not bb:
                    print("MISSING", name)
                    continue
                sy = await p.evaluate("window.scrollY")
                x = max(0, min(1280 - w, bb["x"] - 40))
                y = max(0, bb["y"] + sy - above)
            await p.screenshot(path=f"clips2/{name}.jpg", type="jpeg", quality=92,
                               full_page=True, clip={"x": x, "y": y, "width": w, "height": h})
            print("ok", name, flush=True)
        await b.close()

asyncio.run(main())
