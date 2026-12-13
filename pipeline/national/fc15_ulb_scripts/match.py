import json,re,difflib
UM='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/urban_money'
TYPEW=r'\b(city|municipal|corporation|corp|municipality|mpl|mpty|council|nagar\s*nigam|nagar\s*palika|nagar\s*panchayat|town\s*panchayat|tp|nn|np|n\s*n|n\s*p|parishad|cantonment|board|the|of|town)\b'
def norm(s):
    s=s.lower(); s=re.sub(r'\(.*?\)','',s); s=re.sub(TYPEW,' ',s)
    s=re.sub(r'[^a-z]','',s)
    for a,b in [('aa','a'),('ee','i'),('oo','u'),('th','t'),('dh','d'),('bh','b'),('kh','k'),('gh','g'),('ph','p'),('sh','s'),('ch','c'),('w','v'),('y','i'),('z','j')]:
        s=s.replace(a,b)
    return s
CFK={'Municipal Corporation':'corp','Municipality':'mun','Town Panchayat':'tp','Cantonment Board':'cb'}
def load(st):
    d=json.load(open(f'{UM}/ulb_{st}.json'))['ulbs']; return list(d.values()) if isinstance(d,dict) else d
def match_all(st, items, overrides=None, cutoff=0.84):
    """items: {name: set_of_allowed_kinds}. returns {name: match or None}"""
    L=load(st); overrides=overrides or {}
    byid={u['cf_ulb_id']:u for u in L}
    res={}; scored=[]
    for name,kinds in items.items():
        if name in overrides:
            cid=overrides[name]
            res[name]=None if cid is None else dict(cf_ulb_id=cid,cf_name=byid[cid]['name'],ulb=byid[cid].get('ulb'),method='manual',score=1.0)
            continue
        n=norm(name); best=[]
        for u in L:
            if CFK.get(u['type'],'mun') not in kinds: continue
            sc=1.0 if norm(u['name'])==n else difflib.SequenceMatcher(None,n,norm(u['name'])).ratio()
            best.append((sc,u))
        best.sort(key=lambda x:-x[0])
        if best and best[0][0]>=cutoff and (len(best)==1 or best[0][0]-best[1][0]>0.02 or best[0][0]==1.0 and best[1][0]<1.0):
            scored.append((best[0][0],name,best[0][1]))
        else: res[name]=None
    used=set(r['cf_ulb_id'] for r in res.values() if r)
    for sc,name,u in sorted(scored,key=lambda x:-x[0]):
        if u['cf_ulb_id'] in used: res[name]=None; continue
        used.add(u['cf_ulb_id'])
        res[name]=dict(cf_ulb_id=u['cf_ulb_id'],cf_name=u['name'],ulb=u.get('ulb'),method='exact_norm' if sc==1.0 else 'fuzzy',score=round(sc,3))
    return res
