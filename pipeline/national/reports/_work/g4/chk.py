import sys, time, urllib.request, urllib.parse, ssl, threading, re
from concurrent.futures import ThreadPoolExecutor
UA="whos-answerable-civic/0.1 (transparency research)"
CTX=ssl.create_default_context()
locks={}; last={}
def chk(u):
    h=urllib.parse.urlparse(u).netloc
    l=locks.setdefault(h,threading.Lock())
    with l:
        w=1.1-(time.time()-last.get(h,0))
        if w>0: time.sleep(w)
        last[h]=time.time()
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=30,context=CTX)
            b=r.read(300000); ct=r.headers.get("Content-Type","")
            t=""
            if b[:4]==b"%PDF": t="PDF"
            else:
                m=re.search(rb"<title[^>]*>(.*?)</title>",b,re.S|re.I); t=(m.group(1).decode("utf8","replace").strip()[:70] if m else "")
            return f"{r.status} {ct[:25]} {len(b)} {t!r} {r.geturl() if r.geturl()!=u else ''} :: {u}"
        except Exception as e:
            return f"ERR {str(e)[:80]} :: {u}"
us=[x.strip() for x in sys.stdin if x.strip()]
with ThreadPoolExecutor(12) as ex:
    for r in ex.map(chk,us): print(r)
