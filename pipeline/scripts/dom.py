import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel="chrome", headless=True)
        pg=await b.new_page()
        await pg.goto("https://mplads.mospi.gov.in/digigov/dashboard.html", wait_until="load", timeout=90000)
        await pg.wait_for_timeout(12000)
        h=await pg.evaluate("""()=>{const l=[...document.querySelectorAll('label.tilekey,label.tilekeys')];return l.map(x=>{let c=x;for(let i=0;i<3;i++)c=c.parentElement;return c.outerHTML.slice(0,900)}).join('\\n-----\\n')}""")
        print(h)
        h2=await pg.evaluate("""()=>[...document.querySelectorAll('select')].map(s=>s.id+':'+[...s.options].slice(0,40).map(o=>o.value+'='+o.text).join('|')).join('\\n')""")
        print(h2)
        await b.close()
asyncio.run(main())
