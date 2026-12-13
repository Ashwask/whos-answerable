import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel="chrome", headless=True)
        pg=await b.new_page(viewport={"width":1600,"height":1000})
        await pg.goto("https://mplads.mospi.gov.in/digigov/dashboard.html", wait_until="load", timeout=90000)
        await pg.wait_for_timeout(12000)
        print(await pg.evaluate("()=>document.getElementById('mydrop').outerHTML.replace(/<option[^>]*>[^<]*<\/option>/g,'').slice(4000,7000)"))
        print(await pg.evaluate("""()=>{let e=document.getElementById('demo');let out=[];while(e){const s=getComputedStyle(e);out.push(e.tagName+'#'+e.id+'.'+e.className+' d='+s.display+' v='+s.visibility);e=e.parentElement};return out.join('\\n')}"""))
        await b.close()
asyncio.run(main())
