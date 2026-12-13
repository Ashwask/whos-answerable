import json,re,collections,math
import pandas as pd
O='oss/data/'
K=json.load(open('oss/kaun369.geojson'))
# ---------- weights legacy -> GBA ----------
x=json.load(open(O+'bengaluru-gba-369-to-datameet-243.json'))['rows']
dm2g=collections.defaultdict(dict)
for r in x:
    g=f"{r['corporation_id']}-{r['ward_no']}"
    for h in r['historical_wards']: dm2g[h['ward_no']][g]=h['legacy_share']
for dm in dm2g:
    s=sum(dm2g[dm].values()); dm2g[dm]={g:v/s for g,v in dm2g[dm].items()} if s else {}
w198=collections.defaultdict(dict)
for r in json.load(open(O+'bbmp2010_198_to_datameet_243.json'))['rows']:
    for w in r['bbmp198_wards']: w198[w['ward_no']][r['datameet243_no']]=w['bbmp198_share']
w225={}
for r in json.load(open(O+'bbmp2023_225_to_datameet_243.json'))['rows']:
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
# ---------- bills ----------
b=pd.read_pickle(O+'bills_clean.pkl'); b=b[b.paid&(b.ward_scheme!='special')].copy()
st=pd.read_pickle(O+'work_status.pkl')['status']
def svc(t):
    t=t.lower()
    for k,pat in [('Garbage','garbage|solid waste|swm|sweep|auto tipper|compactor|debris|black spot|pourakarmika'),('Streetlights','street ?light|slm|led|lighting'),('Drains','drain|swd|culvert|desilt|nala|valley'),('Footpaths','footpath|foot path|pavement|kerb'),('Parks','park|garden|tree|horticult|greenery'),('Roads','road|asphalt|white ?top|pothole|concret|junction|flyover|underpass|grade separator')]:
        if re.search(pat,t): return k
    return 'Other'
b['service']=(b.work_description.fillna('')+' '+b.work_order_title.fillna('')+' '+b.budget_head.fillna('')).map(svc)
b['yr']=b.date.astype(str).str[:4]
b['ddo']=b.ddo_name.fillna('').str.replace(r'^ddo\d+\s+','',regex=True)
b['status']=b.job_number.map(st)
W={k:weights(*k) for k in b[['ward_scheme','ward_number']].drop_duplicates().itertuples(index=False,name=None)}
SV=collections.defaultdict(lambda:collections.defaultdict(float)); YR=collections.defaultdict(lambda:collections.defaultdict(float))
STc=collections.defaultdict(lambda:collections.defaultdict(float)); CON=collections.defaultdict(lambda:collections.defaultdict(float)); DDO=collections.defaultdict(lambda:collections.defaultdict(float))
for (sch,n),grp in b.groupby(['ward_scheme','ward_number']):
    ws=W.get((sch,n),{})
    if not ws: continue
    sv=grp.groupby('service').net_amount.sum(); yr=grp.groupby('yr').net_amount.sum()
    stt=grp.drop_duplicates('job_number').status.value_counts(); con=grp.groupby('entity').net_amount.sum(); dd=grp.groupby('ddo').net_amount.sum()
    for g,v in ws.items():
        if v<0.02: continue
        for k,a in sv.items(): SV[g][k]+=a*v
        for k,a in yr.items(): YR[g][k]+=a*v
        for k,a in stt.items(): STc[g][k]+=a*v
        for k,a in con.items(): CON[g][k]+=a*v
        for k,a in dd.items(): DDO[g][k]+=a*v
# ---------- complaints (new ward names, since Aug 2026) ----------
gr=pd.read_csv(O+'grievances.csv.gz',usecols=['Category','Grievance Date','Ward Name','Zone Name','Staff Name','Staff Designation'])
gr=gr[gr['Grievance Date'].astype(str).str[:10]>='2026-08-01']
norm=lambda s:re.sub(r'[^a-z]','',str(s).lower().replace('ward',''))
byname=collections.defaultdict(list)
for f in K['features']: byname[norm(f['properties']['ward_name'])].append(f"{f['properties']['corporation_id']}-{f['properties']['ward_no']}")
gr['gid']=gr['Ward Name'].map(lambda w: byname.get(norm(w),[None])[0] if len(byname.get(norm(w),[]))==1 else None)
gr=gr[gr.gid.notna()]
gr['des']=gr['Staff Designation'].astype(str).str.extract(r'/\s*([A-Za-z]+)\s*$')[0].str.upper()
gr['who']=gr['Staff Name'].astype(str).str.replace(r'/.*$','',regex=True).str.strip()
COMP={}
for gid,grp in gr.groupby('gid'):
    cat=grp.Category.value_counts()
    def top(des): 
        s=grp[grp.des.isin(des)&(grp.who.str.len()>1)&~grp.who.str.contains(r'\d{6,}')].who.value_counts()
        return [n.title() for n in s.index[:2]]
    COMP[gid]={'n':int(len(grp)),'top':cat.index[0] if len(cat) else '','topn':int(cat.iloc[0]) if len(cat) else 0,'ae':top(['AE','AEE','JE']),'hi':top(['JHI','SHI','HIO'])}
# ---------- MLAs from ECI 2023 ----------
e=pd.read_excel('verify/raw/ae23_succ.xlsx',header=None,skiprows=2); e.columns=['state','ac','name','winner','sex','party','sym']
MLA={int(float(r.ac)):[re.sub(r'\s+',' ',str(r.winner)).strip().title(),r.party,str(r['name'])] for _,r in e.iterrows() if re.match(r'^\d+(\.0)?$',str(r.ac))}
# ---------- simplify polygons ----------
def rdp(pts,eps):
    if len(pts)<3: return pts
    a,b2=pts[0],pts[-1]; dx,dy=b2[0]-a[0],b2[1]-a[1]; L=math.hypot(dx,dy) or 1e-12
    dmax,idx=0,0
    for i in range(1,len(pts)-1):
        d=abs(dy*pts[i][0]-dx*pts[i][1]+b2[0]*a[1]-b2[1]*a[0])/L
        if d>dmax: dmax,idx=d,i
    if dmax>eps: return rdp(pts[:idx+1],eps)[:-1]+rdp(pts[idx:],eps)
    return [a,b2]
SERV=['Roads','Drains','Footpaths','Streetlights','Parks','Garbage','Other']
wards=[];shapes={}
for f in K['features']:
    p=f['properties']; gid=f"{p['corporation_id']}-{p['ward_no']}"
    geom=f['geometry']; polys=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
    shapes[gid]=[[[round(x,4),round(y,4)] for x,y in rdp([pt[:2] for pt in poly[0]],0.0004)] for poly in polys]
    sv=SV.get(gid,{}); tot=sum(sv.values()); stt=STc.get(gid,{}); tw=sum(stt.values())
    mla=MLA.get(int(p['assembly_no'] or 0),['NF','',''])
    wards.append({'id':gid,'n':p['ward_name'],'kn':p.get('ward_name_kn',''),'c':p['corporation'],'ac':p['assembly_constituency'],'acn':p['assembly_no'],'pop':p.get('population') or 0,'z':p.get('zone_name',''),
      'cx':round(p['center_lng'],4),'cy':round(p['center_lat'],4),
      'cr':round(tot/1e7,2),'sv':{k:round(sv.get(k,0)/1e7,2) for k in SERV if sv.get(k,0)>=1e5},
      'yr':[[y,round(v/1e7,2)] for y,v in sorted(YR.get(gid,{}).items()) if '2015'<=y<='2026'],
      'st':{k:round(v,1) for k,v in stt.items()},'doc':round(100*stt.get('Completion documented',0)/tw) if tw>=5 else None,'works':round(tw),
      'top':[[k,round(v/1e7,2)] for k,v in sorted(CON.get(gid,{}).items(),key=lambda z:-z[1])[:6]],
      'ddo':[k for k,v in sorted(DDO.get(gid,{}).items(),key=lambda z:-z[1])[:2]],
      'cmp':COMP.get(gid),'mla':mla})
cityTop=b.groupby('entity').net_amount.sum().sort_values(ascending=False).head(12)
allp=pd.read_pickle(O+'bills_clean.pkl'); allp=allp[allp.paid]
meta={'total_cr':round(allp.net_amount.sum()/1e7,0),'ward_cr':round(b.net_amount.sum()/1e7,0),'contractors':int(allp.entity.nunique()),'works':int(allp.job_number.nunique()),
      'top':[[k,round(v/1e7,1)] for k,v in allp.groupby('entity').net_amount.sum().sort_values(ascending=False).head(12).items()],
      'year':[[y,round(v/1e7,0)] for y,v in allp.assign(yr=allp.date.astype(str).str[:4]).groupby('yr').net_amount.sum().items() if '2015'<=y<='2026'],
      'comp_n':int(len(gr)),'comp_since':'2026-08-01'}
js='const CITY='+json.dumps(wards,ensure_ascii=False,separators=(',',':'))+';\nconst CITYSHAPES='+json.dumps(shapes,separators=(',',':'))+';\nconst CITYMETA='+json.dumps(meta,ensure_ascii=False,separators=(',',':'))+';\n'
open('city.js','w').write(js)
print('wards',len(wards),'size KB',len(js)//1024,'| with ₹',sum(1 for w in wards if w['cr']>0),'| with doc%',sum(1 for w in wards if w['doc'] is not None),'| with complaints',sum(1 for w in wards if w['cmp']),'| AE names',sum(1 for w in wards if w['cmp'] and w['cmp']['ae']))
w4=[w for w in wards if w['id']=='1-4'][0]; print('Ward 4 check:',w4['n'],w4['cr'],w4['doc'],w4['mla'],w4['cmp'])
print(meta['total_cr'],meta['ward_cr'],meta['top'][:4])
