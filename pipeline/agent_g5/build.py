import json,sys,re
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/more/'
spec=json.load(open(sys.argv[1]))
t=json.load(open(B+'targets.json'))[spec['city']]['totals']
keys=["title","sector","cost_rs","status","agency","contractor","start","completion","source","source_type","evidence","as_of","also_in","note"]
P=[]
for p in spec['projects']:
    q={k:p.get(k) for k in keys}
    if q['also_in'] is None: q['also_in']=[]
    if q['note'] is None: del q['note']
    P.append(q)
cost=sum(p['cost_rs'] for p in P if p['cost_rs'] and p['source_type']!='scp')
scp=sum(p['cost_rs'] for p in P if p['cost_rs'] and p['source_type']=='scp')
nscp=sum(1 for p in P if p['source_type']=='scp')
urls=[]
for p in P:
    for u in [p['source']]+p['also_in']:
        if u and u not in urls: urls.append(u)
for u in spec.get('extra_urls',[]):
    if u not in urls: urls.append(u)
n=len(P); nc=sum(1 for p in P if p['cost_rs'] and p['source_type']!='scp')
gap=f"{n} rows incl. {nscp} SCP proposal rows (Rs {scp/1e7:.2f} cr, excluded from cost_rs); {n-nscp} non-SCP rows ({nc} with cost) vs official {t['projects']} projects; Rs {cost/1e7:.2f} cr of Rs {t['cost_rs']/1e7:.2f} cr ({100*cost/t['cost_rs']:.0f}%). "+spec.get('gap_extra','')
out={"city":spec['city'],"projects":P,"reconciled":{"rows":n,"cost_rs":cost,"official_total_projects":t['projects'],"official_total_cost_rs":t['cost_rs'],"gap_note":gap},"source_urls":urls,"tried_not_found":spec['tried']}
s=json.dumps(out,indent=1,ensure_ascii=False).replace('\u2014','-').replace('\u2013','-')
assert '—' not in s and '–' not in s, 'dash'
open(B+'cities/'+spec['slug']+'.json','w').write(s)
print(spec['slug'],n,nc,cost/1e7)
