import re, json
D='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/raw/spv_faridabad/'
SRC='https://cag.gov.in/uploads/download_audit_report/2025/Report-No-3-of-2025-Haryana-English---13-01-2026-signed-069aac3830a3120.72272611.pdf'
M=r'(\d{2} \w+ \d{4}|October 17)'
lines=[]
for p in (206,207,208): lines+= [l.strip() for l in open(D+'r_a102-%d.txt'%p) if l.strip()]
rows=[]; city='karnal'
for l in lines:
    m=re.match(r'^(\d+(?:\(\w+\))?|\(\w+\))\s+(.+?)(?:\s+'+M+r'\s+'+M+r'(?:\s+([\d,]+|-))?)?$',l)
    if not m or 'Appendix' in l: 
        if rows and not re.match(M,l) and not l.startswith(('Source','Note','Raia','Range','(Reference','Statement')) and not re.search(r'\d{4}$',l): rows[-1]['title']+=' '+l
        continue
    sl=m.group(1)
    n=re.match(r'\d+',sl)
    if n and int(n.group())>=40: city='faridabad'
    rows.append({'sl':sl,'city':city,'title':m.group(2).replace('|','').strip(),'sched':m.group(3),'actual':m.group(4),'delay':m.group(5)})
# merged rows inherit dates
for grp in (('37','38','39'),('41','42','43'),tuple(str(i) for i in range(58,68))):
    base=[r for r in rows if r['sl']==grp[0]][0]
    for r in rows:
        if r['sl'] in grp[1:]: r['sched'],r['actual'],r['delay']=base['sched'],base['actual'],base['delay']; r['merged']=grp[0]
out={'karnal':[],'faridabad':[]}
for r in rows:
    ref='CAG Haryana Report 3 of 2025, Appendix 10.2 (delay in completion) sl %s; scheduled completion %s; delay %s days'%(r['sl'],r['sched'],r['delay'])
    if r.get('merged'): ref+='; dates shown jointly with sl %s'%r['merged']
    if r['sl'] in [str(i) for i in range(58,68)]: ref+='; merged and awarded with road projects'
    out[r['city']].append({'title':r['title'],'completion':r['actual'],'agency':'Karnal Smart City Limited' if r['city']=='karnal' else 'Faridabad Smart City Limited','source':SRC,'as_of':'2024-06-30','ref':ref})
# Appendix 10.4 Karnal, cost of work
l4=[]
for p in (212,213,214): l4+=[l.strip() for l in open(D+'r_a104-%d.txt'%p) if l.strip()]
k4=[]
for l in l4:
    if l.startswith(('Appendix','(Reference','Statement','(=','Outside ABD','Non-ICT','Source','Compliance')): continue
    m=re.match(r'^(\d+\s?(?:\(\w+\)|Gi\))?|\(\w+\)|[AB])\s+(.+?)\s+([\d.]+)\s+([\d.]+)$',l)
    if m:
        k4.append({'sl':m.group(1),'title':m.group(2).replace('|','').strip(),'cost':float(m.group(3)),'paid':m.group(4)})
    elif k4: k4[-1]['title']+=' '+l.replace('|','').strip()
for r in k4:
    out['karnal'].append({'title':r['title'],'cost_crore':r['cost'],'agency':'Karnal Smart City Limited','source':SRC,'as_of':'2024-06-30','ref':'CAG Haryana Report 3 of 2025, Appendix 10.4 (projects outside ABD / non-ICT pan-city, as on 30 June 2024) sl %s; title text includes the Location column; cost_rs = Cost of work; payment upto 30 June 2024 Rs %s crore'%(r['sl'].replace('Gi)','(i)'),r['paid'])})
json.dump(out,open(D+'hr_rows.json','w'),indent=1,ensure_ascii=False)
print(len(out['karnal']),len(out['faridabad']),len(k4))
for r in out['faridabad'][:3]+out['karnal'][-3:]: print(r)
