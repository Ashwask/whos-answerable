import sys, time, os, json, urllib.request, urllib.parse, hashlib, ssl
UA="whos-answerable-civic/0.1 (transparency research)"
STAMP="/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/fc15_ulb/raw/.last"
def get(url, out=None, data=None, headers=None):
    host=urllib.parse.urlparse(url).netloc
    os.makedirs(STAMP,exist_ok=True)
    sf=os.path.join(STAMP,host)
    if os.path.exists(sf):
        dt=time.time()-os.path.getmtime(sf)
        if dt<1.1: time.sleep(1.1-dt)
    h={"User-Agent":UA}; h.update(headers or {})
    req=urllib.request.Request(url,data=data,headers=h)
    for i in range(3):
        try:
            ctx=ssl.create_default_context(); ctx.options|=getattr(ssl,'OP_LEGACY_SERVER_CONNECT',0x4)
            r=urllib.request.urlopen(req,timeout=60,context=ctx); b=r.read(); break
        except urllib.error.HTTPError as e:
            open(sf,'w').close()
            if e.code in (429,500,502,503,504) and i<2: time.sleep(5*(i+1)); continue
            raise
    open(sf,'w').close()
    if out:
        os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(b)
    return b
if __name__=="__main__":
    url=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else None
    try:
        b=get(url,out)
        if not out: sys.stdout.buffer.write(b)
        else: print(len(b), hashlib.sha256(b).hexdigest()[:12], out)
    except Exception as e: print("ERR",url,e); sys.exit(1)
