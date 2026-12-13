import json, sys, re
# usage: build.py spec.json out.json targets.json
spec = json.load(open(sys.argv[1])); t = json.load(open(sys.argv[3]))[spec["city"]]["totals"]
keys = ["title","sector","cost_rs","status","agency","contractor","start","completion","source","source_type","evidence","as_of","also_in","note"]
ps = []
for p in spec["projects"]:
    q = {k: p.get(k) for k in keys}
    if q["also_in"] is None: q["also_in"] = []
    if q["note"] is None: del q["note"]
    ps.append(q)
cost = sum(p["cost_rs"] for p in ps if p["cost_rs"] is not None and p["source_type"]!="scp")
scp = [p for p in ps if p["source_type"]=="scp"]; scpc = sum(p["cost_rs"] or 0 for p in scp)
urls = []
for p in ps:
    for u in [p["source"]] + p["also_in"]:
        if u and u not in urls: urls.append(u)
for u in spec.get("extra_urls", []):
    if u not in urls: urls.append(u)
n = len(ps); nc = sum(1 for p in ps if p["cost_rs"] is not None and p["source_type"]!="scp")
gap = spec["gap_note"].format(n=n, nc=nc, cr=round(cost/1e7,2), ocr=round(t["cost_rs"]/1e7,2), op=t["projects"], ns=len(scp), scr=round(scpc/1e7,2), ni=n-len(scp))
out = {"city": spec["city"], "projects": ps,
       "reconciled": {"rows": n, "cost_rs": cost, "official_total_projects": t["projects"], "official_total_cost_rs": t["cost_rs"], "gap_note": gap},
       "source_urls": urls, "tried_not_found": spec["tried_not_found"]}
s = json.dumps(out, indent=1, ensure_ascii=False)
assert not re.search("[–—]", s), "dash found"
open(sys.argv[2], "w").write(s)
print(spec["city"], "rows", n, "scp", len(scp), "with cost", nc, "sum cr", round(cost/1e7,2), "official", t["projects"], round(t["cost_rs"]/1e7,2))
