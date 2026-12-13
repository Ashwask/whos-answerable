import json, time, urllib.request, os, sys
UA="whos-answerable-civic/0.1 (transparency research)"
OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
B="https://egramswaraj.gov.in/"
last=[0.0]
def get(path, fn):
    fp=os.path.join(OUT,fn)
    if os.path.exists(fp):
        try: return json.load(open(fp))
        except Exception: pass
    for a in range(4):
        w=1.1-(time.time()-last[0])
        if w>0: time.sleep(w)
        last[0]=time.time()
        try:
            r=urllib.request.urlopen(urllib.request.Request(B+path,headers={"User-Agent":UA,"Accept":"application/json"}),timeout=180).read()
            d=json.loads(r) if r.strip() else []
            json.dump(d,open(fp,"w"))
            return d
        except Exception as e:
            print("err",path,e,flush=True); time.sleep(5*(a+1))
    return None
GPY=set(sys.argv[2].split(","))
YEARS=["2025-2026","2024-2025","2023-2024","2022-2023","2021-2022","2026-2027"]
for fy in sorted(YEARS,key=lambda y:(y not in GPY, YEARS.index(y))):
    sts=get(f"recExpStateNew.do?finYear={fy}&schemeCode=3287", f"state_{fy}.json") or []
    print(fy,"states",len(sts),flush=True)
    for s in sts:
        sc=s["statecode"]
        ds=get(f"recExpZpVpNew.do?finYear={fy}&schemeCode=3287&stateCode={sc}", f"zpvp_{sc}_{fy}.json") or []
        n=0
        if fy not in GPY: ds_gp=[]
        else: ds_gp=ds
        for d in ds_gp:
            dc=d["lBCode"]
            v=get(f"recExpVpNew.do?finYear={fy}&schemeCode=3287&stateCode={sc}&districtCode={dc}", f"vp_{sc}_{dc}_{fy}.json")
            n+=len(v or [])
        print(fy,sc,s.get("statenameenglish"),"districts",len(ds),"gps",n,flush=True)
print("DONE",flush=True)
