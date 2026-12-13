import json, time, urllib.request, os
UA="whos-answerable-civic/0.1 (transparency research)"
d=json.load(open("dl/ogd/csr_only.json"))
os.makedirs("dl/ogd/csv",exist_ok=True)
for u,r in d.items():
    f=f"dl/ogd/csv/{u}.csv"
    if os.path.exists(f) or not r["datafile"]: continue
    try:
        req=urllib.request.Request(r["datafile"],headers={"User-Agent":UA})
        open(f,"wb").write(urllib.request.urlopen(req,timeout=60).read())
    except Exception as e: print("ERR",u,e)
    time.sleep(1.1)
print("done")
