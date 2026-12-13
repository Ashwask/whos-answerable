import sys, json, asyncio
from playwright.async_api import async_playwright
OUT=sys.argv[1]; LIMIT=int(sys.argv[2])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel="chrome", headless=True)
        pg=await b.new_page(viewport={"width":1600,"height":1000})
        log=[]; ctx=["init"]
        async def onresp(r):
            rq=r.request
            if rq.resource_type in ("xhr","fetch"):
                try: body=await r.text()
                except Exception: body=""
                log.append({"url":r.url,"post":rq.post_data,"status":r.status,"body":body,"when":ctx[0]})
        pg.on("response", lambda r: asyncio.ensure_future(onresp(r)))
        await pg.goto("https://mplads.mospi.gov.in/digigov/dashboard.html", wait_until="load", timeout=90000)
        await pg.wait_for_timeout(12000)
        try: await pg.locator("button.btn-close").first.click(timeout=5000)
        except Exception: pass
        await pg.wait_for_timeout(1500)
        n=0
        for house in ["lok","rajya"]:
            await pg.locator("#"+house).click(); await pg.wait_for_timeout(6000)
            if house=="rajya":
                # pick Sitting tenure
                await pg.locator("#dropdownMenuButton1").click(); await pg.wait_for_timeout(800)
                await pg.locator("#select2-tenure-container").click(); await pg.locator(".select2-results__option", has_text="Sitting").first.click(); await pg.wait_for_timeout(3000)
                await pg.keyboard.press("Escape")
            await pg.locator("#dropdownMenuButton1").click(); await pg.wait_for_timeout(800)
            await pg.locator("#select2-demo-container").click(); await pg.locator(".select2-results__option", has_text="Karnataka").first.click()
            await pg.wait_for_timeout(5000)
            mps=await pg.evaluate("()=>[...document.querySelector('#MpName').options].filter(o=>o.value).map(o=>[o.value,o.text])")
            for mid,name in mps:
                if n>=LIMIT: break
                n+=1; ctx[0]=house+"|"+mid+"|"+name
                if not await pg.locator("#select2-MpName-container").is_visible():
                    await pg.locator("#dropdownMenuButton1").click(); await pg.wait_for_timeout(800)
                await pg.locator("#select2-MpName-container").click(); await pg.wait_for_timeout(500)
                await pg.locator(".select2-results__option", has_text=name.strip()).first.click(); await pg.wait_for_timeout(1500)
                await pg.locator("#searchFilter").click(); await pg.wait_for_timeout(7000)
                tiles=await pg.evaluate("()=>[...document.querySelectorAll('div.Dashboard-tile')].map(d=>d.getAttribute('value')+' :: '+d.innerText.replace(/\\s+/g,' ')+' :: '+(d.title||''))")
                log.append({"when":ctx[0],"dom_tiles":tiles})
                print(ctx[0], flush=True)
            open(OUT+"/allmp.json","w").write(json.dumps(log))
        open(OUT+"/allmp.json","w").write(json.dumps(log))
        await b.close()
asyncio.run(main())
