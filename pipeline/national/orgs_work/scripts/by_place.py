import json, sys, os, re, collections
sys.path.insert(0,"scripts"); import lookup as L
BP=collections.defaultdict(list); unm=collections.Counter()
def nodash(s):
    return s.replace("—",", ").replace("–"," to ") if isinstance(s,str) else s
def item(org,typ,what,year,link,source,status,**kw):
    d={"org":nodash(org),"type":typ,"what":nodash(what),"year":year,"link":link,"source":source,"status":status}
    d.update({k:nodash(v) for k,v in kw.items() if v not in (None,"",[])})
    return d
def short(s,n=240):
    s=s.strip(); return s if len(s)<=n else s[:n].rsplit(" ",1)[0]+"..."
# 1 RF partners
rf=json.load(open("rf_partners.json"))
for st,e in rf["states"].items():
    for i in e["items"]:
        it=item(i["org"],i["type"],short((i["strand"]+": " if i["kind"]=="grove_post" else "")+i["what"]),i["year"],i["link"],i["source"],i["status"],via="Rainmatter Foundation partner (grove-landscape)",places=", ".join(i["places"]))
        if i["districts"]:
            for d in i["districts"]: BP[f"district:{d['dt']}"].append(it)
        else: BP[f"state:{st}"].append(it)
# 2 CSR
csr=json.load(open("csr_by_district.json"))
for k,v in csr.items():
    if k.startswith("_"): continue
    for c in v["top_companies"]:
        it=item(c[0],"csr",f"CSR spend Rs {c[1]} crore in FY {v['fy']} ({c[2]})",2024,v["source"],v["source"],"official",fy=v["fy"])
        BP[f"district:{k}" if k.isdigit() else f"state:{v['st']}"].append(it if k.isdigit() else dict(it,place=v["dt_name"]))
# 3 scheme partners (skip UP works agencies: contractors, belong to money/contracts)
for r in json.load(open("scheme_partners.json")):
    if r["scheme"]=="JJM UP works agency": continue
    it=item(r["org"],"govt_partner",r["what"],r["year"],r["link"],r["source"],r["status"],scheme=r["scheme"])
    s=L.state(r["st"]) if r.get("st") else None
    if r["level"]=="district" and s:
        d=L.district(s[0],r["district"])
        if d: BP[f"district:{d[0]}"].append(it); continue
        unm[(r["st"],r["district"])]+=1
        BP[f"state:{s[0]}"].append(dict(it,place=r["district"])); continue
    if s: BP[f"state:{s[0]}"].append(dict(it,note="head office state; works nationally" if r["level"]=="national" else None) if r["level"]=="national" else it)
    else: BP["national"].append(it)
# 4 civic orgs
if os.path.exists("civic_items.json"):
    for r in json.load(open("civic_items.json")):
        slug=re.sub(r"[^a-z0-9]+","-",(r.get("city") or "").lower()).strip("-")
        it=item(r["org"],r.get("type","ngo"),(r.get("initiative")+": " if r.get("initiative") else "")+r["what"],r.get("year"),r["link"],r.get("source",r["link"]),r.get("status","reported"))
        if not slug:
            s=L.state(r.get("st") or "") if r.get("st") else None
            d=L.district(s[0],r["district"]) if s and r.get("district") else None
            if d: BP[f"district:{d[0]}"].append(it); continue
            BP[f"state:{s[0]}" if s else "national"].append(it); continue
        if r.get("ward_id") not in (None,""): BP[f"ward:{slug}:{r['ward_id']}"].append(it)
        else: BP[f"city:{slug}"].append(it)
for k in BP:
    for it in BP[k]:
        for kk in list(it):
            if it[kk] is None and kk not in ("year",): del it[kk]
out=dict(sorted(BP.items()))
s=json.dumps(out,ensure_ascii=False,separators=(",",":"))
assert "—" not in s and "–" not in s
open("by_place.json","w").write(s)
c=collections.Counter(k.split(":")[0] for k in out)
n=collections.Counter(k.split(":")[0] for k in out for _ in out[k])
print("keys",dict(c),"items",dict(n),"unmatched districts",sum(unm.values()),list(unm)[:10])
print("types",collections.Counter(i["type"] for v in out.values() for i in v))
