import sys, time, urllib.request, urllib.parse, ssl, threading, collections
from concurrent.futures import ThreadPoolExecutor
UA="whos-answerable-civic/0.1 (transparency research)"
CTX=ssl.create_default_context()
urls=[l.strip() for l in sys.stdin if l.strip()]
byhost=collections.defaultdict(list)
for u in urls: byhost[urllib.parse.urlparse(u).netloc].append(u)
def run(host):
    out=[]
    for u in byhost[host]:
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=25,context=CTX)
            d=r.read(400000); ct=r.headers.get("Content-Type","")
            t=""
            import re
            m=re.search(rb"<title[^>]*>(.*?)</title>",d,re.S|re.I)
            if m: t=m.group(1).decode("utf-8","replace").strip()[:80]
            out.append(f"{r.status} {ct[:25]} {u} -> {r.geturl() if r.geturl()!=u else ''} | {t}")
        except Exception as e:
            out.append(f"ERR {u} {str(e)[:90]}")
        time.sleep(1.1)
    return out
with ThreadPoolExecutor(16) as ex:
    for res in ex.map(run, list(byhost)):
        for l in res: print(l, flush=True)
