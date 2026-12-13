import pandas as pd,json,re,math,collections
p=pd.read_csv('projects.csv.zip',low_memory=False,usecols=['project_id','project_name','department','sub_department','district','constituency','stage','original_cost','original_completion_date','revised_completion_date','project_sub_type','procurement_office','officer_designation','priority','last_updated'])
DM={'kalaburgi':'Kalaburagi','kolara':'Kolar','bengalururural':'Bengaluru Rural','bengaluruurban':'Bengaluru Urban','chamarajanagara':'Chamarajanagara','chikkaballapura':'Chikkaballapura','shivamogga':'Shivamogga'}
G=json.load(open('ka_districts.json')); NAMES=list(G)
nk=lambda s:re.sub(r'[^a-z]','',str(s).lower())
canon={nk(n):n for n in NAMES}; canon.update({k:v for k,v in DM.items()})
def dist(s):
    s=str(s)
    if ',' in s: return 'Multi-district'
    return canon.get(nk(s))
p['d']=p.district.map(dist)
p['due']=pd.to_datetime(p.revised_completion_date.fillna(p.original_completion_date),errors='coerce')
p['late']=(p.due<'2026-12-12')&(p.stage!='Completed')
p['cr']=p.original_cost/1e7
print('unmapped',p.d.isna().sum(),'multi',int((p.d=='Multi-district').sum()))
# MLAs: ECI 2023 -> district via Parivartane constituency majority
e=pd.read_excel('../verify/raw/ae23_succ.xlsx',header=None,skiprows=2); e.columns=['state','ac','name','winner','sex','party','sym']
e=e[e.ac.astype(str).str.match(r'^\d+(\.0)?$')]
pc=p.dropna(subset=['constituency','d']); pc=pc[pc.d!='Multi-district']
cm=pc.groupby(pc.constituency.map(lambda s:nk(re.sub(r'\(.*?\)','',str(s))))).d.agg(lambda x:x.value_counts().index[0]).to_dict()
mlas=collections.defaultdict(list); miss=[]
for _,r in e.iterrows():
    key=nk(re.sub(r'\(.*?\)','',str(r['name'])))
    d=cm.get(key) or next((v for k,v in cm.items() if len(key)>4 and (key in k or k in key)),None)
    if d: mlas[d].append([int(float(r.ac)),str(r['name']).strip(),re.sub(r'\s+',' ',str(r.winner)).title(),r.party])
    else: miss.append(str(r['name']))
print('MLAs mapped',sum(len(v) for v in mlas.values()),'missing',len(miss),miss[:20])
dc=json.load(open('../verify/dcs_check.json'))['results']
DCM={}
for r in dc:
    k=nk(r['district'].split('(')[0]); n=canon.get(k) or canon.get(DM.get(k,'')) or next((v for kk,v in canon.items() if kk.startswith(k[:6])),None)
    if n: DCM[n]=[r['official_site'] if isinstance(r.get('official_site'),str) else r.get('ours'),r.get('since_verified') or 'NF',r.get('status')]
print('DCs mapped',len(DCM))
def simp(ring,eps=0.01):
    ring=[pt[:2] for pt in ring]
    def rdp(pts):
        if len(pts)<3: return pts
        a,b=pts[0],pts[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
        if L<1e-12: return pts
        dm,ix=0,0
        for i in range(1,len(pts)-1):
            dd=abs(dy*pts[i][0]-dx*pts[i][1]+b[0]*a[1]-b[1]*a[0])/L
            if dd>dm: dm,ix=dd,i
        return rdp(pts[:ix+1])[:-1]+rdp(pts[ix:]) if dm>eps else [a,b]
    a=ring[0]; ix=max(range(len(ring)),key=lambda i:(ring[i][0]-a[0])**2+(ring[i][1]-a[1])**2)
    return [[round(x,3),round(y,3)] for x,y in rdp(ring[:ix+1])[:-1]+rdp(ring[ix:])]
SH={}
for n,v in G.items():
    g=v['geom']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    SH[n]=[simp(pl[0],0.004) for pl in polys if len(pl[0])>3]
D=[]
for n in NAMES:
    q=p[p.d==n]
    stg=q.stage.value_counts().to_dict()
    dep=q.groupby('department').cr.sum().sort_values(ascending=False).head(6)
    sub=q.groupby('project_sub_type').cr.sum().sort_values(ascending=False).head(6)
    off=q.groupby('procurement_office').cr.sum().sort_values(ascending=False).head(5)
    late=q[q.late].sort_values('cr',ascending=False)
    D.append({'n':n,'projects':int(len(q)),'cr':round(q.cr.sum(),1),'stage':{k:int(v) for k,v in stg.items()},
      'dep':[[k,round(v,1)] for k,v in dep.items()],'sub':[[k,round(v,1)] for k,v in sub.items()],'off':[[k,round(v,1)] for k,v in off.items()],
      'dated':int(q.due.notna().sum()),'late_n':int(q.late.sum()),'late_cr':round(late.cr.sum(),1),
      'late_top':[[str(r.project_name)[:110],str(r.department).replace(' Department',''),round(r.cr,1),str(r.due)[:10],str(r.stage),str(r.procurement_office)[:60] if pd.notna(r.procurement_office) else 'NF',str(r.project_id)] for r in late.head(8).itertuples()],
      'dc':DCM.get(n),'mlas':sorted(mlas.get(n,[]))})
m=p[p.d.notna()]
meta={'projects':int(len(p)),'cr':round(p.cr.sum()),'stage':p.stage.value_counts().to_dict(),'late_n':int(p.late.sum()),'late_cr':round(p[p.late].cr.sum()),'dated':int(p.due.notna().sum()),
 'dep':[[k,round(v)] for k,v in p.groupby('department').cr.sum().sort_values(ascending=False).head(8).items()],'multi':int((p.d=='Multi-district').sum()),'multi_cr':round(p[p.d=='Multi-district'].cr.sum()),'updated':str(p.last_updated.max())[:10]}
js='const KA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\nconst KASHAPES='+json.dumps(SH,separators=(',',':'))+';\nconst KAMETA='+json.dumps(meta,ensure_ascii=False,separators=(',',':'))+';\n'
open('ka.js','w').write(js); print('KB',len(js)//1024); print(meta)
print([(d['n'],d['projects'],d['cr'],d['late_n'],len(d['mlas'])) for d in D][:8])
