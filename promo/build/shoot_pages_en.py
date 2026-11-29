import asyncio
from playwright.async_api import async_playwright
P=[("site","https://emkay.ai/"),("home","https://emkay.ai/home/"),("kiosk","https://emkay.ai/kiosk/"),("capsule","https://emkay.ai/capsule/"),
("dev","https://dev.emkay.ai/"),("devblocks","https://dev.emkay.ai/blocks/"),("devcode","https://dev.emkay.ai/code/"),("gallery","https://dev.emkay.ai/gallery/"),
("store","https://store.emkay.ai/"),("store-karaoke","https://store.emkay.ai/?skill=ovos-skill-karaoke"),("store-jamband","https://store.emkay.ai/?skill=ovos-skill-jamband"),
("store-andersen","https://store.emkay.ai/?skill=ovos-skill-andersen-tales"),("blocks","https://blocks.emkay.ai/")]
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        for n,u in P:
            ctx=await b.new_context(viewport={"width":1280,"height":720},device_scale_factor=1.5,locale="en-US")
            p=await ctx.new_page()
            try: await p.goto(u,wait_until="networkidle",timeout=60000)
            except Exception as e: print(n,e)
            await p.wait_for_timeout(3000)
            full = not n.startswith("store-") and n!="blocks"
            await p.screenshot(path=f"full_en/{n}.jpg",type="jpeg",quality=92,full_page=full); print(n,flush=True)
            await ctx.close()
        await b.close()
asyncio.run(main())
