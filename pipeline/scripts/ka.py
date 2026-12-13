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
                log.append({"url":r.url,"post":rq.post_data,"status":r.status,"body":body,"when":ctx[0]})
        ctx=["init"]
        pg.on("response", lambda r: asyncio.ensure_future(onresp(r)))
        await pg.goto("https://mplads.mospi.gov.in/digigov/dashboard.html", wait_until="load", timeout=90000)
        await pg.wait_for_timeout(12000)
        try: await pg.locator("button.btn-close").first.click(timeout=5000)
        except Exception: pass
        await pg.wait_for_timeout(2000)
        for house in ["Lok Sabha","Rajya Sabha"]:
            ctx[0]=house+":toggle"
            if house=="Rajya Sabha":
                await pg.get_by_text("Rajya Sabha", exact=True).first.click(timeout=10000)
                await pg.wait_for_timeout(8000)
                if house=="Rajya Sabha":
                    opts=await pg.evaluate("()=>[...document.querySelector('#tenure').options].map(o=>o.value+'='+o.text)")
                    print("RS tenure opts",opts)
            ctx[0]=house+":state"
            await pg.evaluate("()=>{$('#demo').val('18').trigger('change'); $('#demo').trigger({type:'select2:select',params:{data:{id:'18'}}})}")
            await pg.wait_for_timeout(8000)
            mps=await pg.evaluate("()=>[...document.querySelector('#MpName').options].map(o=>o.value+'='+o.text)")
            cons=await pg.evaluate("()=>[...document.querySelector('#constituency').options].map(o=>o.value+'='+o.text)")
            print(house,"MPs",mps[:60]); print(house,"cons",cons[:40])
            for tid in ["Works Recommended","Works Sanctioned","Works Completed","Expenditure on Completed and On-going Works as on Date","Allocated Limit for Hon'ble MPs"]:
                ctx[0]=house+":tile:"+tid
                try:
                    await pg.locator(f'div.Dashboard-tile[value="{tid}"]').first.click(timeout=10000)
                except Exception as e: print("fail",tid,str(e)[:150])
                await pg.wait_for_timeout(7000)
        open(OUT+"/ka.json","w").write(json.dumps(log))
        await b.close()
asyncio.run(main())
