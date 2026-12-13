import sys, time, urllib.request, urllib.parse, ssl, re, concurrent.futures as cf
UA="whos-answerable-civic/0.1 (transparency research)"
CTX=ssl.create_default_context()
def one(u):
    try:
        req=urllib.request.Request(u,headers={"User-Agent":UA})
        with urllib.request.urlopen(req,timeout=25,context=CTX) as r:
            d=r.read(200000); ct=r.headers.get("Content-Type","")
            t=re.search(rb"<title[^>]*>(.*?)</title>",d,re.S|re.I)
            return f"{r.status}\t{ct[:25]}\t{r.geturl()[:70]}\t{(t.group(1).decode('utf8','replace').strip()[:60] if t else '')}"
    except urllib.error.HTTPError as e: return f"HTTP{e.code}"
    except Exception as e: return "ERR "+str(e)[:80]
urls=[l.strip() for l in sys.stdin if l.strip()]
# group by host, sequential per host, parallel across hosts
from collections import defaultdict
g=defaultdict(list)
for u in urls: g[urllib.parse.urlparse(u).netloc].append(u)
def run(lst):
    out=[]
    for u in lst:
        out.append((u,one(u))); time.sleep(1.1)
    return out
with cf.ThreadPoolExecutor(12) as ex:
    for res in ex.map(run,g.values()):
        for u,r in res: print(u,"\t",r,flush=True)
