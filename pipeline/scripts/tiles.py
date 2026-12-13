import sys, json, asyncio
from playwright.async_api import async_playwright
OUT=sys.argv[1]
TILES=["Works Recommended","Works Sanctioned","Works Completed","Expenditure on Completed and On-going Works as on Date","Allocated Limit for Hon'ble MPs"]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel="chrome", headless=True)
        pg=await b.new_page()
        log=[]
        async def onresp(r):
            rq=r.request
            if rq.resource_type in ("xhr","fetch"):
                try: body=await r.text()
                except Exception: body=""
                log.append({"url":r.url,"post":rq.post_data,"status":r.status,"body":body})
        pg.on("response", lambda r: asyncio.ensure_future(onresp(r)))
        await pg.goto("https://mplads.mospi.gov.in/digigov/dashboard.html", wait_until="load", timeout=90000)
        await pg.wait_for_timeout(15000)
        for sel in ["button.btn-close",".modal button.close","[data-bs-dismiss=modal]",".modal .close"]:
            try:
                el=pg.locator(sel).first
                if await el.count() and await el.is_visible():
                    await el.click(timeout=5000); print("closed via",sel); break
            except Exception as e: pass
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(3000)
        await pg.screenshot(path=OUT+"/after_close.png")
        for house in ["Lok Sabha","Rajya Sabha"]:
            try:
                await pg.get_by_text(house, exact=True).first.click(timeout=10000)
                await pg.wait_for_timeout(8000)
            except Exception as e: print("house click fail",house,e)
            for t in TILES:
                try:
                    await pg.get_by_text(t, exact=True).first.click(timeout=10000)
                    await pg.wait_for_timeout(8000)
                except Exception as e: print("tile fail",house,t,str(e)[:200])
        open(OUT+"/tiles.json","w").write(json.dumps(log))
        await b.close()
asyncio.run(main())
