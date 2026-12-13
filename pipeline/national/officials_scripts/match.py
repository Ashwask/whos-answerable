import json, re, glob, os, difflib
from bs4 import BeautifulSoup
S='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/officials'
SUB={'andamannicobar':'AN','andhrapradesh':'AP','arunachalpradesh':'AR','bihar':'BR','chhattisgarh':'CG','ddd':'DN','delhi':'DL','goa':'GA','gujarat':'GJ','haryana':'HR','himachalpradesh':'HP','jammukashmir':'JK','jharkhand':'JH','karnataka':'KA','kerala':'KL','ladakh':'LA','madhyapradesh':'MP','maharashtra':'MH','manipur':'MN','meghalaya':'ML','mizoram':'MZ','nagaland':'NL','puducherry':'PY','punjab':'PB','sikkim':'SK','tamilnadu':'TN','telangana':'TS','tripura':'TR','uttarakhand':'UK','uttarpradesh':'UP','westbengal':'WB'}
master=json.load(open(S+'/work/master.json'))
def norm(x): return re.sub(r'[^a-z]','',x.lower().replace('district',''))
listing={}
for f in glob.glob(S+'/dl/states/*.html'):
  st=os.path.basename(f)[:-5]
  if st not in SUB or os.path.getsize(f)==0: continue
  s=BeautifulSoup(open(f,encoding='utf-8',errors='ignore'),'lxml')
  items=[]
  for d in s.select('.dist-content'):
    a=d.find('a',href=True)
    if not a: continue
    img=a.find('img'); sp=a.get_text(' ',strip=True)
    names=[sp]+([img['alt']] if img and img.get('alt') else [])
    host=re.sub(r'^https?://','',a['href']).split('/')[0]
    items.append((names,host))
  listing[SUB[st]]=items
dom={}
unmatched={}
for ab,items in listing.items():
  codes=[c for c in master if master[c]['abbr']==ab]
  used=set()
  for names,host in items:
    keys=set()
    for n in names:
      keys.add(norm(n)); 
      for m in re.findall(r'\(([^)]*)\)',n): keys.add(norm(m))
      keys.add(norm(re.sub(r'\(.*?\)','',n)))
    keys.add(norm(host.split('.')[0]))
    best=None;bs=0
    for c in codes:
      if c in used: continue
      ck={norm(master[c]['dt_name']),norm(master[c].get('alt','')),norm(re.sub(r'\(.*?\)','',master[c]['dt_name']))}
      sc=max(difflib.SequenceMatcher(None,a,b).ratio() for a in keys for b in ck if a and b)
      if sc>bs: bs,best=sc,c
    if best and bs>=0.8:
      dom[best]=host; used.add(best)
    else:
      unmatched.setdefault(ab,[]).append((names[0],host,best and master[best]['dt_name'],round(bs,2)))
json.dump(dom,open(S+'/work/domains.json','w'),indent=0)
print('matched',len(dom))
for ab,u in unmatched.items(): print(ab,u)
miss={}
for c in master:
  if c not in dom: miss.setdefault(master[c]['abbr'],[]).append(master[c]['dt_name'])
for ab in sorted(miss): print('MISS',ab,len(miss[ab]),miss[ab][:12])
