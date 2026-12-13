import json,os,re,sys,glob
B=sys.argv[1]; SC=B+'/smartcities'; S=SC+'/raw/sansad'
sys.path.insert(0,B+'/smartcities_scripts'); from annex_parse import parse
cities=json.load(open(SC+'/cities.json'))
CN={c['city']:c for c in cities}
# URL map for parliament files
url={}
for q in json.load(open(S+'/ls_smart.json')):
    url['ls%s_%s_%s_%s'%(q['_ls'],q['type'][0],q['quesNo'],q['date'].replace('.',''))]=q['questionsFilePath']
for q in json.load(open(S+'/rs_smart.json')):
    if q.get('files'): url['rs%s_%s_%d_%s'%(q['ses_no'],q['qtype'].strip()[0],int(q['qno']),q['adate'][:10])]=q['files']
CR=1e7
def clean_title(t):
    t=re.split(r'\s*(?:As per (?:the )?information provided|\(?Source\s*[:\-]|\(As reported|As reported by)',t)[0]
    t=re.sub(r'\s+',' ',t).strip(' ,;')
    return t
def norm_status(tail,sect,default):
    t=(tail or '').strip()
    m=re.search(r'(Work\s+Completed|Completed|Work\s+in\s+Progress[^A-Za-z]*\d*%?|In\s+Progress|Ongoing|Under\s+Implementation|Under\s+Progress|Under|Work\s+Order\s+Issued|At implementation stage|Tender\w*)',t,re.I)
    if m:
        s=m.group(1).strip()
        if s.lower()=='under': s='Under implementation'
        return s
    if sect: return {'completed':'Completed'}.get(sect.lower(),sect[0].upper()+sect[1:])
    return default
SPECS=[
 # file, city or None (column), start regex, as_of, default status, extra
 ('pdf/ls18_U_1893_30072026','New Town Kolkata','Project Name','2026-03-31',None,{}),
 ('pdf/ls18_S_411_21082025','Gwalior','Project Name','2025-07-31',None,{}),
 ('pdf/ls18_U_1807_01082024','Moradabad','Project Name','2024-07-12',None,{}),
 ('pdf/ls18_U_2768_12122024','Chandigarh','Project Name','2024-12-03','Completed',{}),
 ('pdf/ls18_U_3417_20032025','Shimla','Project name','2025-03-04',None,{}),
 ('rspdf/rs260_U_1980_2023-08-07','Amaravati','Project Name','2023-07-07',None,{}),
 ('rspdf/rs267_U_2625_2025-03-24','Ranchi','Project Name','2025-03-04','Completed',{}),
 ('rspdf/rs268_U_93_2025-07-21',None,'Project Name','2025-07-11','Ongoing',{'cities':['Aligarh','Agra','Bareilly','Jhansi','Kanpur','Lucknow','Moradabad','Prayagraj','Saharanpur','Varanasi','Faridabad','Karnal']}),
 ('rspdf/rs270_S_254_2026-03-16','Guwahati','Project Name','2026-03-01',None,{}),
 ('rspdf/rs270_U_2611_2026-03-16','Patna','Project Name','2026-03-01',None,{}),
 ('rspdf/rs271_S_9_2026-07-20',None,'B. Status','2026-03-31','At implementation stage',{'cities':['Amritsar','Jalandhar','Ludhiana']}),
 ('pdf/ls17_S_112_09022023','Udaipur','Annexure-I','2023-01-27',None,{}),
 ('pdf/ls17_U_882_07122023','Panaji','Annexure-I in reply','2023-11-24',None,{}),
 ('rspdf/rs262_U_876_2023-12-11',None,'Annexure-I','2023-11-27',None,{'heads':['Amaravati','Kakinada','Tirupati','Visakhapatnam'],'align':'bottom'}),
 ('rspdf/rs271_U_1648_2026-08-03',None,'Project-wise','2026-03-31',None,{'cities':['Jammu','Srinagar']}),
]
parl={}  # city -> {'projects':[], 'source':url, 'kind':'full'|'partial'}
for f,city,start,asof,dflt,extra in SPECS:
    key=f.split('/')[-1]; src=url.get(key)
    rows=parse(S+'/'+f+'.txt',start=start,cities=extra.get('cities'),heads=extra.get('heads'),align=extra.get('align'))
    seen=set()
    for r in rows:
        c=city or r['city']
        t=r['title']
        if not c and extra.get('cities'):
            for cn in extra['cities']:
                if re.search(r'\b'+cn+r'\b',t): c=cn; t=re.sub(r'\b'+cn+r'\b','',t,count=1); break
        t=clean_title(t)
        if not c or not t or re.search(r'claimed|utilized',t,re.I) and len(t)<60: continue
        if not r['costs']: continue
        k=(c,t.lower(),r['costs'][0])
        if k in seen: continue
        seen.add(k)
        p={'title':t,'sector':None,'cost_rs':round(r['costs'][0]*CR),'status':norm_status(r['tail'],r['sect'],dflt),'agency':None,'contractor':None,
           'start':None,'completion':None,'source':src,'as_of':asof}
        if key.startswith('rs268_U_93'):
            m=re.search(r'(\d{2}-\d{2}-\d{4})',r['tail']); p['completion']=m.group(1) if m else None
            p['physical_progress_pct']=r['costs'][1] if len(r['costs'])>1 else None
        if key.startswith('rs271_S_9') and len(r['costs'])>1:
            p['physical_progress_pct']=r['costs'][1]
        d=parl.setdefault(c,{'projects':[],'sources':set(),'kinds':set()})
        d['projects'].append(p); d['sources'].add(src)
        d['kinds'].add('ongoing only' if dflt in ('Ongoing','At implementation stage') else 'full')
# data.gov.in project-wise: Bhubaneswar, slum redevelopment
DG=SC+'/raw/dgi_csv/'
def dgurl(u): return 'https://api.data.gov.in/resource/'+u
j=json.load(open(DG+'d410328f-d724-4d1c-8e5d-7fef3d780ebb.json'))
for r in j['records']:
    if not r.get('projects') or 'total' in str(r.get('sl__no_','')).lower(): continue
    try: cost=float(r['_total'])
    except: continue
    d=parl.setdefault('Bhubaneswar',{'projects':[],'sources':set(),'kinds':set()})
    d['projects'].append({'title':r['projects'].strip(),'sector':None,'cost_rs':round(cost*CR),'status':None,'agency':None,'contractor':None,'start':None,'completion':None,'source':dgurl('d410328f-d724-4d1c-8e5d-7fef3d780ebb'),'as_of':'2023-03-03'})
    d['sources'].add(dgurl('d410328f-d724-4d1c-8e5d-7fef3d780ebb')); d['kinds'].add('full')
slum={}
j=json.load(open(DG+'1af08167-ee9d-4799-a3d5-5b7fb4a8029a.json'))
for r in j['records']:
    c=(r.get('smart_city') or '').strip()
    if not c or not r.get('project'): continue
    try: cost=float(r['cost'])
    except: cost=None
    slum.setdefault(c,[]).append({'title':r['project'].strip(),'sector':'Slum redevelopment','cost_rs':round(cost*CR) if cost is not None else None,'status':r.get('status'),'agency':None,'contractor':None,'start':None,'completion':None,'source':dgurl('1af08167-ee9d-4799-a3d5-5b7fb4a8029a'),'as_of':'2022-12-02'})
# totals: RS 270 SQ 169 as on 01-03-2026
TOT={}
j=json.load(open(DG+'26cf2c2c-11b6-4c27-a20c-c39bea5e95ab.json'))
def num(x):
    try: return float(x)
    except: return None
ALT={'Bengaluru':'Bengaluru','Kalyan-Dombivali':'Kalyan','Pimpri-Chinchwad':'Pimpri','Hubballi-Dharwad':'Hubballi','New Town Kolkata':'New Town','Greater Warangal':'Warangal','NDMC':'NDMC','Atal Nagar':'Atal Nagar','Tiruchirappalli':'Tiruchira','Thoothukudi':'Thoothukudi','Biharsharif':'Bihar','Aurangabad':'Aurangabad'}
for r in j['records']:
    TOT[r['city'].strip()]=r
def find_tot(city):
    if city in TOT: return TOT[city]
    k=ALT.get(city,city).lower()
    for n,r in TOT.items():
        if n.lower().startswith(k[:6]) or k[:6] in n.lower(): return r
    return None
spv={}
for f in glob.glob(SC+'/spv/*.json'):
    try: d=json.load(open(f))
    except Exception as e: print('bad',f,e); continue
    spv[d.get('slug') or os.path.basename(f)[:-5]]=d
out={};cov=[]
TOTSRC='https://api.data.gov.in/resource/26cf2c2c-11b6-4c27-a20c-c39bea5e95ab'
for c in cities:
    name=c['city']; sd=spv.get(c['slug'],{}); pd=parl.get(name)
    sp=[p for p in (sd.get('projects') or []) if p.get('title')]
    pp=pd['projects'] if pd else []
    # choose primary list: parliamentary full list unless SPV list is larger
    score=lambda L:len(L)+2*sum(1 for p in L if p.get('cost_rs'))+sum(1 for p in L if p.get('contractor'))
    if pp and score(pp)>=score(sp):
        primary,ps='parliament',pp
    elif sp: primary,ps='spv',sp
    else: primary,ps=None,[]
    supp=[]
    if not ps and name in slum: ps=slum[name]; primary='parliament (slum redevelopment only)'
    t=find_tot(name)
    totals=None
    if t:
        totals={'projects':int(num(t['total_projects___no__of_projects']) or 0) if num(t['total_projects___no__of_projects']) is not None else None,
          'cost_rs':round(num(t['total_projects___cost_of_projects'])*CR) if num(t['total_projects___cost_of_projects']) is not None else None,
          'completed':int(num(t['completed_projects___no__of_projects'])) if num(t['completed_projects___no__of_projects']) is not None else None,
          'completed_cost_rs':round(num(t['completed_projects___cost_of_projects'])*CR) if num(t['completed_projects___cost_of_projects']) is not None else None,
          'ongoing':int(num(t['at_implementation_stage___no__of_projects'])) if num(t['at_implementation_stage___no__of_projects']) is not None else None,
          'ongoing_cost_rs':round(num(t['at_implementation_stage___cost_of_projects'])*CR) if num(t['at_implementation_stage___cost_of_projects']) is not None else None,
          'goi_funds_claimed_rs':round(num(t['status_of_goi_funds___goi_funds_claimed'])*CR) if num(t['status_of_goi_funds___goi_funds_claimed']) is not None else None,
          'goi_funds_utilized_rs':round(num(t['status_of_goi_funds___goi_funds_utilized'])*CR) if num(t['status_of_goi_funds___goi_funds_utilized']) is not None else None,
          'status':'official','source':TOTSRC,'as_of':'2026-03-01','note':'Rajya Sabha Starred Q 169, 9 March 2026, MoHUA; amounts published in Rs crore, converted. Totals as published, not summed from the project list.','city_as_published':t['city']}
    srcs=[]
    for p in ps:
        if p.get('source') and p['source'] not in srcs: srcs.append(p['source'])
    for u in (sd.get('source_urls') or [])+(sorted(pd['sources']) if pd else []):
        if u and u not in srcs: srcs.append(u)
    if TOTSRC not in srcs: srcs.append(TOTSRC)
    for p in ps: p.setdefault('status_kind','official')
    out[name]={'state_abbr':c['st_abbr'],'spv':sd.get('spv'),'spv_url':sd.get('spv_url'),'list_source':primary,
        'projects':ps,'totals':totals,'source_urls':srcs,
        'alt_list':({'from':'spv' if primary=='parliament' else 'parliament','projects':len(sp) if primary=='parliament' else len(pp)} if (sp and pp) else None),
        'note':sd.get('note')}
    tp=totals['projects'] if totals else None
    cov.append((name,c['st_abbr'],len(ps),primary,tp,sum(1 for p in ps if p.get('cost_rs')),sum(1 for p in ps if p.get('status')),sum(1 for p in ps if p.get('contractor')),sum(1 for p in ps if p.get('agency')),len(sp),len(pp)))
s=json.dumps(out,ensure_ascii=False)
s=s.replace('—',' - ').replace('–','-')
open(SC+'/projects.json','w').write(s)
json.dump(cov,open(SC+'/coverage.json','w'))
print('cities with list',sum(1 for x in cov if x[2]),'projects',sum(x[2] for x in cov))
