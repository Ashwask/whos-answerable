import json,re
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/'
d=json.load(open(B+'national/smartcities/more/projects_more.json'))
m=json.load(open(B+'national/smartcities/ulb_match.json'))
DASH=re.compile('[–—]')
def cl(s): return DASH.sub('-',str(s or '')).strip()
def cr(r): return None if r in (None,'') else round(float(r)/1e7,1)
EV={'official':'Official record','reported':'Reported'}
NOTE={'Salem':'Work names translated from the Tamil budget book.',
 'Thoothukudi':'Progress mostly as of May 2022 (Smart City company portal).',
 'Pune':'Costs are 2018 estimates from the Smart City company documents.',
 'Bhagalpur':'Costs are tender estimates.'}
towns={}; out={}
for city,v in d.items():
  real=[p for p in v['projects'] if p.get('source_type')!='scp']
  plan=[p for p in v['projects'] if p.get('source_type')=='scp']
  real.sort(key=lambda p:-(p.get('cost_rs') or 0)); plan.sort(key=lambda p:-(p.get('cost_rs') or 0))
  P=[[cl(p['title']),cl(p.get('sector')),cr(p.get('cost_rs')),cl(p.get('status')),cl(p.get('agency')),cl(p.get('contractor')),p.get('source') or '',cl(p.get('as_of')),EV.get(p.get('evidence'),'Reported')] for p in real]
  Q=[[cl(p['title']),cl(p.get('sector')),cr(p.get('cost_rs'))] for p in plan]
  out[city]=(P,Q)
  x=m.get(city); ab=x['state_abbr']; ab='DN' if ab=='DD' else ab
  if x['cf_ulb_id']:
    towns.setdefault(ab,[]).append((x['cf_ulb_id'],city,P,Q))
for ab,L in towns.items():
  f=B+f'app/data/in/town/{ab}.json'; T=json.load(open(f))
  for cid,city,P,Q in L:
    s=T[cid]['scm']
    s['p']=P; s['np']=len(P); s['plan']=Q[:80]; s['nplan']=len(Q)
    if city in NOTE: s['note']=NOTE[city]
  json.dump(T,open(f,'w'),ensure_ascii=False,separators=(',',':'),allow_nan=False)
  print(ab,[(c,len(P),len(Q)) for _,c,P,Q in L])
s=json.load(open(B+'app/data/in/scm.json'))
for c in s['by']['LD']:
  if c[0]=='Kavaratti':
    P,Q=out['Kavaratti']; c[8]=len(P); c[9]=[[p[0],p[2],p[3],p[5]] for p in P]
json.dump(s,open(B+'app/data/in/scm.json','w'),ensure_ascii=False,separators=(',',':'),allow_nan=False)
