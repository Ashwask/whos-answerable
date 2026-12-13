import json, sys, re
sys.path.insert(0,"scripts"); import lookup as L
G="dl/grove/"
work=json.load(open(G+"work.json"))["states"]
reg=json.load(open(G+"registry.json"))["partners"]
wp=json.load(open(G+"workplaces.json"))["places"]
REPO="https://github.com/Ashwask/grove-landscape"
role2type={"impl":"ngo","res":"research","net":"ngo","civic":"ngo","tech":"civic_tech","media":"ngo","edu":"ngo","fund":"foundation"}
def clean(s): return (s or "").replace("—",", ").replace("–"," to ").strip()
out={"_meta":{"title":"Rainmatter Foundation partners: work by state and district","source":REPO,"files":["data/work.json","data/workplaces.json","data/registry.json"],"as_of":"2026-12-12","method":"work.json items are partners' own posts on The Grove (grove.rainmatter.org), with a verbatim quote, extracted in the grove-landscape repo; workplaces.json is where each partner's own website says it works. District LGD codes matched by name from places; unmatched places kept as text.","status_note":"status 'self': the organisation's own statement about its work"},"states":{}}
unst=set()
def add(stname, item):
    s=L.state(stname)
    if not s: unst.add(stname); return
    st,sn=s
    e=out["states"].setdefault(str(st),{"st":st,"st_name":sn,"items":[]})
    e["items"].append(item)
n=0
for stname,v in work.items():
    s=L.state(stname)
    for it in v["items"]:
        dts=[]
        for p in it["places"]:
            d=L.district(s[0] if s else None,p)
            if d and d[0] not in [x["dt"] for x in dts]: dts.append({"dt":d[0],"dt_name":d[1]})
        r=reg.get(it["partner"],{})
        add(stname,{"org":clean(it["partner"]),"type":role2type.get(r.get("role"),"ngo"),"strand":clean(it["strand"]),"what":clean(it["what"]),"places":it["places"],"districts":dts,"year":int(it["date"][:4]) if it.get("date") else None,"date":it.get("date"),"link":it["url"],"quote":clean(it["quote"]),"source":REPO+"/blob/main/data/work.json","kind":"grove_post","status":"self"}); n+=1
m=0
for org,lst in wp.items():
    r=reg.get(org,{})
    for w in lst:
        s=L.state(w["state"]); dts=[]
        if s and w.get("place"):
            d=L.district(s[0],w["place"])
            if d: dts.append({"dt":d[0],"dt_name":d[1]})
        add(w["state"],{"org":clean(org),"type":role2type.get(r.get("role"),"ngo"),"strand":"Works on the ground here (own website)","what":"Says on its website: \""+clean(w["quote"])+"\"","places":[w["place"]] if w.get("place") else [],"districts":dts,"year":None,"link":w["source"],"quote":clean(w["quote"]),"source":REPO+"/blob/main/data/workplaces.json","kind":"own_website","status":"self"}); m+=1
def deep(x):
    if isinstance(x,str): return clean(x) if x.strip()==x else clean(x)
    if isinstance(x,list): return [deep(v) for v in x]
    if isinstance(x,dict): return {k:deep(v) for k,v in x.items()}
    return x
out=deep(out)
json.dump(out,open("rf_partners.json","w"),ensure_ascii=False,separators=(",",":"))
nd=sum(1 for e in out["states"].values() for i in e["items"] if i["districts"])
print("grove items",n,"website items",m,"states",len(out["states"]),"items w/ district",nd,"unmatched",unst)
print("districts",len({d["dt"] for e in out["states"].values() for i in e["items"] for d in i["districts"]}),"orgs",len({i["org"] for e in out["states"].values() for i in e["items"]}))
