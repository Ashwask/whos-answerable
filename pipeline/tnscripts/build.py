import json,sys,os
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/more'
spec=json.load(open(sys.argv[1]))
t=json.load(open(B+'/targets.json'))[spec['city']]['totals']
keys=["title","sector","cost_rs","status","agency","contractor","start","completion","source","source_type","evidence","as_of","also_in","note"]
P=[]
for p in spec['projects']:
    r={k:p.get(k) for k in keys}
    if r['also_in'] is None: r['also_in']=[]
    if r['cost_rs'] is not None: r['cost_rs']=int(round(r['cost_rs']))
    if r['note'] is None: del r['note']
    P.append(r)
cost=sum(p['cost_rs'] for p in P if p['cost_rs'])
scp=[p for p in P if p['source_type']=='scp']
impl=[p for p in P if p['source_type']!='scp']
ic=sum(p['cost_rs'] for p in impl if p['cost_rs'])
gap=f"{len(impl)} non-SCP rows of {t['projects']} official projects ({100*len(impl)/t['projects']:.0f}%), Rs {ic/1e7:.2f} cr of Rs {t['cost_rs']/1e7:.2f} cr ({100*ic/t['cost_rs']:.0f}%); {len(scp)} SCP proposal rows listed but excluded from this comparison. "+spec.get('gap_extra','')
urls=[]
for p in P:
    for u in [p['source']]+p['also_in']:
        if u and u not in urls: urls.append(u)
for u in spec.get('extra_urls',[]):
    if u not in urls: urls.append(u)
out={"city":spec['city'],"projects":P,"reconciled":{"rows":len(P),"cost_rs":cost,"official_total_projects":t['projects'],"official_total_cost_rs":t['cost_rs'],"gap_note":gap},"source_urls":urls,"tried_not_found":spec['tried']}
s=json.dumps(out,indent=1,ensure_ascii=False)
assert '—' not in s and '–' not in s, 'dash'
open(f"{B}/cities/{spec['slug']}.json",'w').write(s)
print(spec['city'],len(P),sum(1 for p in P if p['cost_rs']),cost/1e7,'cr')
