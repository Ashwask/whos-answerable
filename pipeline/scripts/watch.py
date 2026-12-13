import sys, json, asyncio
from playwright.async_api import async_playwright
OUT=sys.argv[1]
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
                log.append({"url":r.url,"method":rq.method,"post":rq.post_data,"status":r.status,"len":len(body),"body":body[:200000]})
        pg.on("response", lambda r: asyncio.ensure_future(onresp(r)))
        await pg.goto("https://mplads.mospi.gov.in/digigov/dashboard.html", wait_until="load", timeout=90000)
        await pg.wait_for_timeout(25000)
        txt=await pg.inner_text("body")
        open(OUT+"/body.txt","w").write(txt)
        await pg.screenshot(path=OUT+"/dash.png", full_page=True)
        open(OUT+"/net.json","w").write(json.dumps(log))
        await b.close()
asyncio.run(main())
