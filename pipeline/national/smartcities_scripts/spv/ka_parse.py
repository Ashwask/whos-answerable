import json, re, sys
R='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/raw/spv_karnataka/'
SRC='https://cag.gov.in/uploads/download_audit_report/2025/Appendicies-06981df9e1cf6c2.09173416.pdf'
AS_OF='2026-12-13'
t=json.load(open(R+'tables.json'))
CITIES={'Bengaluru':'bengaluru','Belagavi':'belagavi','Davanagere':'davanagere','Hubballi-Dharwad':'hubballi-dharwad','Huballi-Dharwad':'hubballi-dharwad','Mangaluru':'mangaluru','Shivamogga':'shivamogga','Tumakuru':'tumakuru'}
SPV={'bengaluru':'Bengaluru Smart City Limited','belagavi':'Belagavi Smart City Limited','davanagere':'Davanagere Smart City Limited','hubballi-dharwad':'Hubballi-Dharwad Smart City Limited','mangaluru':'Mangaluru Smart City Limited','shivamogga':'Shivamogga Smart City Limited','tumakuru':'Tumakuru Smart City Limited'}
def clean(s): return re.sub(r'\s+',' ',s.replace('–',' to ').replace('—',' ')).strip()
rows={k:[] for k in SPV}
def norm(c): return re.sub(r'\s+',' ',c.replace('\n',' ')).strip()
# Appendix 1.1(a) pages 1-4 ongoing, 1.1(b) pages 5-8 completed
for pgset,status in (((1,2,3,4),'Ongoing'),((5,6,7,8),'Completed')):
    last=None
    for o in t:
        if o['page'] not in pgset or len(o['rows'])<20: continue
        splitT=any(x['page']==o['page'] and len(x['rows'])<5 and x['rows'][0][0]=='Transportation and' for x in t)
        for r in o['rows']:
            c=[norm(x) for x in r if x and norm(x)]
            if not c: continue
            if re.fullmatch(r'\d+',c[0]) and len(c)>=3 and c[1] in CITIES:
                last={'slug':CITIES[c[1]],'title':c[2],'sector':c[3] if len(c)>3 else None,'status':status,'split':splitT}
                rows[last['slug']].append(last)
            elif last and c[0] not in ('Sl','No','Sl No','Sl.') and len(c)<=2:
                for x in c:
                    if last['sector'] and x.capitalize() in ('Mobility','Employment','Management','Service','Inclusiveness','and Mobility'): last['sector']+=' '+x.capitalize()
                    else: last['title']+=' '+x
for k in rows:
    for r in rows[k]:
        if r['sector'] is None and r.pop('split'): r['sector']='Transportation and Mobility'
        r.pop('split',None)
# Appendix 2.2 pages 23-24: project id + awarded cost
ids=[]
for o in t:
    if o['page'] not in (23,24) or len(o['rows'])<20: continue
    for r in o['rows']:
        c=[norm(x) for x in r if x and norm(x)]
        if len(c)>=5 and re.fullmatch(r'\d+',c[0]) and c[1].startswith('KAR'):
            ids.append((c[1].replace(' ',''),c[2],c[3],c[-1]))
seen=set()
pending={}
for pid,city,title,cost in ids:
    if pid in seen: continue
    seen.add(pid); pending[pid]=(city,title,cost)
print(len(ids),len(pending))
json.dump({'a11':rows,'a22':pending},open(R+'parsed_stage1.json','w'),indent=1,ensure_ascii=False)
for k in rows: print(k,len(rows[k]))
