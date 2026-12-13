# usage: python3 write_city.py <spec.json>  ; spec has city fields and projects with cost_lakh/cost_crore helpers
import json, sys, re
R='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/spv/'
sp=json.load(open(sys.argv[1]))
keys=['title','sector','cost_rs','status','agency','contractor','start','completion','source','as_of']
P=[]
for p in sp.get('projects',[]):
    q={k:p.get(k) for k in keys}
    if p.get('cost_lakh') is not None: q['cost_rs']=round(p['cost_lakh']*1e5)
    if p.get('cost_crore') is not None: q['cost_rs']=round(p['cost_crore']*1e7)
    q['source']=q['source'] or sp['default_source']; q['as_of']=q['as_of'] or sp['default_as_of']
    for k in ('project_id','ref'):
        if p.get(k): q[k]=p[k]
    P.append(q)
out={k:sp.get(k) for k in ('city','slug','st_abbr','spv','spv_url')}
out['projects']=P; out['source_urls']=sp['source_urls']; out['note']=sp['note']
s=json.dumps(out,indent=1,ensure_ascii=False)
s=s.replace('\u2013','-').replace('\u2014','-')
open(R+out['slug']+'.json','w').write(s); print(out['slug'],len(P))
