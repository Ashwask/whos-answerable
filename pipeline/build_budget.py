import json,re,collections,pandas as pd
exec(open('build_city.py').read().split('# ---------- bills ----------')[0])
O='oss/data/'; BD='budget/'
CORP={1:'central',2:'north',3:'east',4:'south',5:'west'}
K2=json.load(open('oss/kaun369.geojson'))
gid2corp={f"{f['properties']['corporation_id']}-{f['properties']['ward_no']}":CORP.get(f['properties']['corporation_id']) for f in K2['features']}
print(set(gid2corp.values()), {f['properties']['corporation_id']:f['properties']['corporation'] for f in K2['features']})
b=pd.read_pickle(O+'bills_clean.pkl'); b=b[b.paid&(b.ward_scheme!='special')]
b=b[b.date.astype(str)>='2026-04-01']
def svc(t):
    t=t.lower()
    if re.search('garbage|solid waste|swm|sweep|auto tipper|compactor|debris|black spot|pourakarmika',t): return '06'
    if re.search('park|garden|tree|horticult|greenery',t): return '09'
    return '05'
b['fn']=(b.work_description.fillna('')+' '+b.budget_head.fillna('')).map(svc)
paid=collections.defaultdict(lambda:collections.defaultdict(float))
for (sch,n),g in b.groupby(['ward_scheme','ward_number']):
    for gid,v in weights(sch,n).items():
        c=gid2corp.get(gid)
        if not c: continue
        for fn,a in g.groupby('fn').net_amount.sum().items(): paid[c][fn]+=a*v
OUT={}
for c in CORP.values():
    li=json.load(open(BD+f'li_{c}.json')); sp=json.load(open(BD+f'sp_{c}.json'))
    fns=[[f['code'],f['name'],round(f['total_2026_27']/100,1),round((f.get('spillover') or 0)/100,1)] for f in li['functions']]
    OUT[c]={'total':round(li['total_2026_27']/100,1),'spill':round(li['total_spillover']/100,1),'fns':fns,
      'paid':{k:round(v/1e7,1) for k,v in paid[c].items()},'speech':sp['speech_date'],'comm':sp['commissioner'],'projects':[]}
    for p in sp['projects']:
        OUT[c]['projects'].append([p['name'][:120],p.get('amount_lakhs'),p.get('function_name') or '',p.get('page'),(p.get('verbatim_quote') or '')[:220]])
# promise -> tender matching (2026 tenders of that corporation)
t=pd.read_csv(O+'tenders.csv.zip',low_memory=False,usecols=['department','title','published_at','status_label','tender_number','estimated_value'])
t=t[t.published_at.astype(str)>='2026-03-28']
STOP=set('and the of to in for at with from by on a an new all city corporation ward wards works work development improvement providing construction bengaluru bangalore project projects road roads main cross'.split())
def toks(s): return {w for w in re.findall(r'[a-z]{4,}',str(s).lower()) if w not in STOP}
for c,d in OUT.items():
    tc=t[t.department.fillna('').str.contains(c.title()+' City Corporation',case=False)]
    tt=[(r.tender_number,r.title,r.status_label,toks(r.title)) for r in tc.itertuples()]
    for p in d['projects']:
        pt=toks(p[0])|toks(p[4][:120])
        best=max(((len(pt&x[3]),x) for x in tt),key=lambda z:z[0],default=(0,None))
        p.append([best[1][0],str(best[1][1])[:110],best[1][2],best[0]] if best[0]>=2 else None)
    print(c,'tenders since speech',len(tt),'| promises with possible tender match',sum(1 for p in d['projects'] if p[-1]),'of',len(d['projects']),'| paid FY26-27 ₹cr',d['paid'])
json.dump(OUT,open('budget/budget_out.json','w'),ensure_ascii=False)
open('budget.js','w').write(('const BUDGET='+json.dumps(OUT,ensure_ascii=False,separators=(',',':'))+';\n').replace('—',' - ').replace('–','-'))
