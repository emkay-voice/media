import asyncio, re
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--use-fake-ui-for-media-stream","--use-fake-device-for-media-stream","--autoplay-policy=no-user-gesture-required","--lang=da-DK"])
        ctx=await b.new_context(viewport={"width":1280,"height":720},device_scale_factor=1.5,locale="da-DK",permissions=["microphone"],
            record_video_dir="vid",record_video_size={"width":1280,"height":720})
        p=await ctx.new_page()
        await p.goto("https://app.emkay.ai/",timeout=90000)
        btn=p.locator("button:visible").filter(has_text=re.compile("defaults|standard",re.I))
        await btn.first.wait_for(timeout=180000)
        await p.wait_for_timeout(1500)
        await btn.first.click()
        for i in range(10):
            await p.wait_for_timeout(5000)
            await p.screenshot(path=f"shots/face-{i}.jpg",type="jpeg",quality=92); print("f",i,flush=True)
        await ctx.close(); await b.close()
asyncio.run(main())
