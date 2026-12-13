import sys, time, urllib.request, urllib.parse, ssl, re
UA="whos-answerable-civic/0.1 (transparency research)"
CTX=ssl.create_default_context()
last={}
def chk(u):
    h=urllib.parse.urlparse(u).netloc
    w=1.1-(time.time()-last.get(h,0))
    if w>0: time.sleep(w)
    last[h]=time.time()
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=30,context=CTX)
        ct=r.headers.get("Content-Type","")
        d=r.read(200000)
        t=""
        m=re.search(rb"<title[^>]*>(.*?)</title>",d,re.S|re.I)
        if m: t=m.group(1).decode("utf-8","replace").strip()[:80]
        return f"{r.status} {ct[:25]} {r.geturl()[:90]} | {t}"
    except Exception as e:
        return "ERR "+str(e)[:100]
for u in sys.argv[1:]:
    print(u, "=>", chk(u), flush=True)
