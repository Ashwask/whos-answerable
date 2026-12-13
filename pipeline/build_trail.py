import json,re,collections,pandas as pd
exec(open('build_city.py').read().split('# ---------- bills ----------')[0])  # weights(), K, crosswalks
O='oss/data/'
# ---- ward name dictionaries (old 198, 225, new 369) -> GBA weights
y=json.load(open(O+'bbmp2010_198_to_datameet_243.json'))
n198={w['ward_no']:w['ward_name'] for w in y['bbmp198_wards']}
z=json.load(open(O+'bbmp2023_225_to_datameet_243.json'))['rows']; n225={r['bbmp225_no']:r['bbmp225_name_en'] for r in z}
names=[]  # (regex, {gid:weight})
def pat(n): 
    toks=[t for t in re.split(r'[^a-z]+',n.lower()) if t and t not in ('ward',)]
    return r'\b'+r'\s*'.join(map(re.escape,toks))+r'\b' if toks and len(''.join(toks))>=6 else None
for n,nm in n198.items():
    p=pat(nm); 
    if p: names.append((p,weights('198',n)))
for n,nm in n225.items():
    p=pat(nm)
    if p: names.append((p,weights('225',n)))
for f in K['features']:
    pr=f['properties']; p=pat(pr['ward_name'])
    if p: names.append((p,{f"{pr['corporation_id']}-{pr['ward_no']}":1.0}))
rx=[(re.compile(p),w) for p,w in names]
t=pd.read_csv(O+'tenders.csv.zip',low_memory=False,usecols=['department','title','published_at','published_by','published_by_office','status_label','awarded_bidders','estimated_value','tender_number'])
t=t[t.department.fillna('').str.contains('Bruhat|City Corporation|Greater Bengaluru|Water Supply|Solid Waste',case=False)]
t['d']=t.published_at.astype(str).str[:10]
t['pub']=t.published_by.fillna('').str.replace(r'^KPE\d+\s*-\s*','',regex=True).str.strip()
def role(o,p):
    s=(str(o)+' '+str(p)).upper()
    for k,lab in [(r'\bCE\b|_CE_|CHIEF ENG','Chief Engineer'),(r'\bSE\b|_SE_|SUPERINT','Superintending Engineer'),(r'\bAEE\b|_AEE','Asst Executive Engineer'),(r'\bEE\b|_EE|EE_','Executive Engineer'),(r'HOR|ADH','Horticulture'),(r'SWM|HEALTH','Health/SWM')]:
        if re.search(k,s): return lab
    return 'Officer'
OFF=collections.defaultdict(lambda:collections.defaultdict(lambda:[None,None,0,'','']))
for r in t.itertuples():
    tl=str(r.title).lower(); hit={}
    for c,w in rx:
        if c.search(tl):
            for g,v in w.items():
                if v>=0.3: hit[g]=1
    if not hit or not r.pub: continue
    for g in hit:
        o=OFF[g][r.pub]
        o[0]=min(o[0],r.d) if o[0] else r.d; o[1]=max(o[1],r.d) if o[1] else r.d; o[2]+=1; o[3]=role(r.published_by_office,r.published_by); o[4]=str(r.department).replace('Bruhat Bengaluru Mahanagara Palike','BBMP').replace('Bengaluru Water Supply And Sewerage Board','BWSSB')
WOFF={g:sorted([[n.title(),v[3],v[4],v[0],v[1],v[2]] for n,v in d.items() if v[2]>=2],key=lambda x:x[4],reverse=True)[:8] for g,d in OFF.items()}
print('wards with named officers',sum(1 for v in WOFF.values() if v),'| example 1-4:',WOFF.get('1-4',[])[:4])
# ---- money trail per work for the works shown on ward pages
ww=json.loads(re.search(r'const WARDWORKS=(\{.*\});',open('ward_works.js').read(),re.S).group(1))
bills_ids={int(x[6]) for v in ww.values() for x in v}
b=pd.read_csv(O+'bills.csv.zip',low_memory=False,usecols=['work_bill_id','job_number','budget_head','category','work_order_number','work_order_date','bill_type','gross_amount','deduction_amount','net_amount','date','current_level_name','approval_remarks','files','contractor_name'])
jobs=set(b[b.work_bill_id.isin(bills_ids)].job_number)
bb=b[b.job_number.isin(jobs)].copy()
def docs(fs):
    out=set()
    for f in fs.dropna():
        try: out|={x.get('type') for x in json.loads(f)}
        except Exception: pass
    return out
TR={}
for j,g in bb.groupby('job_number'):
    d=docs(g.files); g=g.sort_values('date')
    TR[j]={'fund':str(g.budget_head.dropna().iloc[0])[:90] if g.budget_head.notna().any() else 'NF','cat':str(g.category.dropna().iloc[0])[:60] if g.category.notna().any() else '',
      'wo':str(g.work_order_number.dropna().iloc[0]) if g.work_order_number.notna().any() else 'NF','wod':str(g.work_order_date.dropna().iloc[0])[:10] if g.work_order_date.notna().any() else 'NF',
      'docs':{k:(k in d) for k in ['AS','TS','DPR','Tender Documents','Agreement','Work Order','M.B.','Quality Certificate','Inspection Report','Photo - Before Work','Photo - After Work','Completion Certificate']},
      'bills':[[str(r.date)[:10],str(r.bill_type),round((r.gross_amount or 0)/1e5,2),round((r.deduction_amount or 0)/1e5,2),round((r.net_amount or 0)/1e5,2),str(r.current_level_name)] for r in g.itertuples()][:8],
      'gross':round(g.gross_amount.sum()/1e5,2),'ded':round(g.deduction_amount.sum()/1e5,2),'net':round(g.net_amount.sum()/1e5,2)}
bid2job=dict(zip(b.work_bill_id.astype(str),b.job_number))
for v in ww.values():
    for x in v: x.append(bid2job.get(x[6],''))
js='const WARDOFF='+json.dumps(WOFF,ensure_ascii=False,separators=(',',':'))+';\nconst TRAIL='+json.dumps(TR,ensure_ascii=False,separators=(',',':'))+';\nconst WARDWORKS='+json.dumps(ww,ensure_ascii=False,separators=(',',':'))+';\n'
open('trail.js','w').write(js.replace('—',' - ').replace('–','-')); print('trails',len(TR),'KB',len(js)//1024)
k=next(iter(TR)); print(TR[k])
