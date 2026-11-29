import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(executable_path="/usr/bin/google-chrome",args=["--use-fake-ui-for-media-stream","--use-fake-device-for-media-stream","--autoplay-policy=no-user-gesture-required"])
        ctx=await b.new_context(viewport={"width":1280,"height":720},device_scale_factor=1.5,locale="en-US",permissions=["microphone"])
        p=await ctx.new_page()
        await p.goto("https://app.emkay.ai/",timeout=90000)
        for i in range(1):
            await p.wait_for_timeout(9000)
            await p.screenshot(path=f"shots_en/app-{i}.jpg",type="jpeg",quality=92); print("app",i,flush=True)
        await b.close()
asyncio.run(main())
