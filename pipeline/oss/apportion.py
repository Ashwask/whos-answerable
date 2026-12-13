import pandas as pd,json,re,collections
D='data/'
b=pd.read_pickle(D+'bills_clean.pkl'); b=b[b.paid]
x=json.load(open(D+'bengaluru-gba-369-to-datameet-243.json'))['rows']
dm2g=collections.defaultdict(dict)
gname={}
for r in x:
    g=f"{r['corporation_id']}-{r['ward_no']}"; gname[g]=r['ward_name']
    for h in r['historical_wards']: dm2g[h['ward_no']][g]=h['legacy_share']
for dm in dm2g:  # normalise
    s=sum(dm2g[dm].values()); dm2g[dm]={g:v/s for g,v in dm2g[dm].items()} if s else {}
y=json.load(open(D+'bbmp2010_198_to_datameet_243.json'))
w198=collections.defaultdict(dict)
for r in y['rows']:
    for w in r['bbmp198_wards']: w198[w['ward_no']][r['datameet243_no']]=w['bbmp198_share']
z=json.load(open(D+'bbmp2023_225_to_datameet_243.json'))['rows']
w225={}
for r in z:
    d={r['datameet243_no']:r['overlap_confidence']}
    if r.get('runner_up_243_no'): d[r['runner_up_243_no']]=r.get('runner_up_share') or 0
    w225[r['bbmp225_no']]=d
def weights(scheme,n):
    try: n=int(n)
    except: return {}
    src={'198':w198.get(n,{}),'225':w225.get(n,{}),'243':{n:1.0}}.get(str(scheme),{})
    tot=sum(src.values()) or 1; out=collections.defaultdict(float)
    for dm,s in src.items():
        for g,v in dm2g.get(dm,{}).items(): out[g]+=s/tot*v
    return dict(out)
keys=b[['ward_scheme','ward_number']].drop_duplicates()
W={(k.ward_scheme,k.ward_number):weights(k.ward_scheme,k.ward_number) for k in keys.itertuples()}
rows=[]
agg=b.groupby(['ward_scheme','ward_number','service' if 'service' in b else 'budget_head']).net_amount.sum() if False else None
import re as _r
def svc(t):
    t=t.lower()
    for k,pat in [('Garbage','garbage|solid waste|swm|sweep|auto tipper|compactor|debris|black spot|pourakarmika'),('Streetlights','street ?light|slm|led|lighting'),('Drains','drain|swd|culvert|desilt|nala|valley'),('Footpaths','footpath|foot path|pavement|kerb'),('Parks','park|garden|tree|horticult|greenery'),('Roads','road|asphalt|white ?top|pothole|concret|junction|flyover|underpass|grade separator')]:
        if _r.search(pat,t): return k
    return 'Other'
b['service']=(b.work_description.fillna('')+' '+b.work_order_title.fillna('')+' '+b.budget_head.fillna('')).map(svc)
g=b.groupby(['ward_scheme','ward_number','service']).agg(net=('net_amount','sum'),bills=('work_bill_id','count')).reset_index()
special=g[g.ward_scheme=='special'].net.sum()
out=collections.defaultdict(lambda:collections.defaultdict(float)); unm=0
for r in g.itertuples():
    if r.ward_scheme=='special': continue
    ws=W.get((r.ward_scheme,r.ward_number),{})
    if not ws: unm+=r.net; continue
    for gw,v in ws.items(): out[gw][r.service]+=r.net*v
res=pd.DataFrame([{'gba_ward':k,'ward_name':gname.get(k),**{s:round(v) for s,v in d.items()}} for k,d in out.items()]).fillna(0)
res['total']=res.drop(columns=['gba_ward','ward_name']).sum(axis=1)
res.sort_values('gba_ward').to_csv(D+'gba369_apportioned_paid_by_service.csv',index=False)
tot=b.net_amount.sum()
print('GBA wards covered',len(res),'of 369 | paid ₹cr total',round(tot/1e7,1),'| ward-tagged apportioned',round(res.total.sum()/1e7,1),'| citywide/special',round(special/1e7,1),'| unmapped',round(unm/1e7,1))
w4=res[res.gba_ward=='1-4']; print('Ward 4 apportioned ₹cr:',(w4.drop(columns=['gba_ward','ward_name']).iloc[0]/1e7).round(2).to_dict())
miss=sorted(set(gname)-set(res.gba_ward)); print('missing wards',len(miss),[gname[m] for m in miss][:12])
