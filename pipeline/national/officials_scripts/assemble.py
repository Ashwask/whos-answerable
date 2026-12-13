import json, re, os, collections, unicodedata
S='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/officials'
m=json.load(open(S+'/work/master.json'))
s3=json.load(open(S+'/work/s3_results.json'))
gen=json.load(open(S+'/work/gen_results.json'))
ww=json.load(open(S+'/work/ww_results.json')) if os.path.exists(S+'/work/ww_results.json') else {}
def clean(t):
  t=unicodedata.normalize('NFKC',t)
  t=t.replace('–','-').replace('—','-').replace('​','').replace('‍','').replace('‌','')
  t=re.sub(r'\s+',' ',t).strip().strip(',').strip()
  return t
def zpclean(p):
  p=clean(p); parts=[x.strip() for x in p.split(',') if x.strip() and not re.search(r'\[at\]|@|\[dot\]|\d{6}',x)]
  if not parts: return 'Chief Executive Officer, Zilla Panchayat'
  if not re.search(r'chief|ceo|c\.e\.o|officer|commissioner',parts[0],re.I): parts=['Chief Executive Officer','Zilla Panchayat']
  if len(parts)==1 and not re.search(r'zil|zp|panchayat|parishad|development officer|development commissioner',parts[0],re.I): parts.append('Zilla Panchayat')
  return ', '.join(parts[:2]) if len(parts)>1 and re.search(r'zil|zp|panchayat|parishad',parts[1],re.I) else parts[0]
dcs={}; src=collections.Counter()
for c,x in m.items():
  rec=None
  if s3.get(c,{}).get('name'):
    r=s3[c]; rec=(r['name'],r['post'],r['url'],r['fetched']); src['s3waas_home']+=1
  elif gen.get(c,{}).get('name'):
    r=gen[c]; rec=(r['name'],r['post'],r['url'],r['fetched']); src['portal_home']+=1
  elif ww.get(c,{}).get('dc'):
    r=ww[c]; rec=(r['dc'][0],r['dc'][1],r['url'],r['fetched']); src['whoswho']+=1
  if rec and (c=='629' or c=='537') and rec[2] and ('pratapgarh.nic.in' in rec[2] or rec[0].strip() in ('ಗದಗ',)): rec=None  # wrong-district domain / no name
  if rec:
    dcs[int(c)]=dict(dt_name=x['dt_name'],st=x['st'],st_name=x['st_name'],st_abbr=x['abbr'],name=clean(rec[0]),post=clean(rec[1]),as_of=rec[3],source=rec[2],status='official')
zp={}
for c,r in ww.items():
  if r.get('zp'):
    x=m[c]; zp[int(c)]=dict(dt_name=x['dt_name'],st=x['st'],st_name=x['st_name'],st_abbr=x['abbr'],name=clean(r['zp'][0]),post=zpclean(r['zp'][1]),as_of=r['fetched'],source=r['url'],status='official')
ZPD=re.compile(r'chief executive|\bCEO\b|ಮುಖ್ಯ ಕಾರ್ಯನಿರ್ವಾಹಕ',re.I)
for c,r in s3.items():
  if int(c) in zp: continue
  for a,b in r.get('boxes',[]):
    for n,d in ((a,b),(b,a)):
      if ZPD.search(d) and not ZPD.search(n) and m[c]['abbr']=='KA':
        x=m[c]; zp[int(c)]=dict(dt_name=x['dt_name'],st=x['st'],st_name=x['st_name'],st_abbr=x['abbr'],name=clean(n),post=clean(d) if re.search('zilla',d,re.I) else clean(d)+' (Zilla Panchayat, per district homepage)',as_of=r['fetched'],source=r['url'],status='official')
json.dump(dict(sorted(dcs.items())),open(S+'/dcs.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(dict(sorted(zp.items())),open(S+'/zp.json','w'),ensure_ascii=False,separators=(',',':'))
tot=collections.Counter(x['abbr'] for x in m.values()); got=collections.Counter(v['st_abbr'] for v in dcs.values()); gz=collections.Counter(v['st_abbr'] for v in zp.values())
miss=collections.defaultdict(list)
for c,x in m.items():
  if int(c) not in dcs: miss[x['abbr']].append(x['dt_name'])
json.dump(dict(tot=tot,got=got,zp=gz,miss=miss,src=src),open(S+'/work/coverage.json','w'),ensure_ascii=False)
print(len(m),len(dcs),len(zp),src)
for k in sorted(tot): print(k,got[k],'/',tot[k],'zp',gz[k],miss.get(k,'') if len(miss.get(k,[]))<12 else len(miss[k]))
