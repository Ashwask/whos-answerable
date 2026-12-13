import sys, json, asyncio
from playwright.async_api import async_playwright
OUT=sys.argv[1]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel="chrome", headless=True)
        pg=await b.new_page()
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
        btns=await pg.evaluate("()=>[...document.querySelectorAll('button,input[type=button],input[type=submit]')].filter(x=>x.offsetParent).map(x=>x.id+'|'+x.className+'|'+(x.innerText||x.value)).join('\\n')")
        print(btns)
        await pg.locator("#select2-demo-container").click(); await pg.keyboard.type("Karnataka"); await pg.wait_for_timeout(800); await pg.keyboard.press("Enter")
        await pg.wait_for_timeout(6000)
        ctx[0]="mp"
        cid=await pg.evaluate("()=>[...document.querySelectorAll('.select2-selection__rendered')].map(x=>x.id).join(',')")
        print("containers",cid)
        await pg.locator("#select2-MpName-container").click(); await pg.keyboard.type("P C Mohan"); await pg.wait_for_timeout(800); await pg.keyboard.press("Enter")
        await pg.wait_for_timeout(8000)
        txt=await pg.inner_text("body")
        open(OUT+"/mp1_body.txt","w").write(txt)
        for tid in ["Works Recommended","Works Sanctioned","Works Completed","Expenditure on Completed and On-going Works as on Date"]:
            ctx[0]="tile:"+tid
            try: await pg.locator(f'div.Dashboard-tile[value="{tid}"]').first.click(timeout=10000)
            except Exception as e: print("fail",tid,str(e)[:150])
            await pg.wait_for_timeout(6000)
        open(OUT+"/mp1.json","w").write(json.dumps(log))
        await pg.screenshot(path=OUT+"/mp1.png", full_page=True)
        await b.close()
asyncio.run(main())
