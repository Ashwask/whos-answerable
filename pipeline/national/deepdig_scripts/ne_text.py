import sys, re
from bs4 import BeautifulSoup
from fx import *
pat=re.compile(sys.argv[1],re.I)
for u in sys.argv[2:]:
  r=get(u,sub='ne',timeout=30)
  if not r: print('NONE',u); continue
  s=BeautifulSoup(r.text,'lxml')
  for t in s(['script','style','noscript']): t.decompose()
  st=[scrub(x) for x in s.stripped_strings]; st=[x for x in st if x]
  print('=====',r.status_code,r.url,len(st))
  seen=set()
  for i,x in enumerate(st):
    if pat.search(x):
      k=tuple(range(max(0,i-2),i+3))
      if i in seen: continue
      seen.update(k); print('  ',' | '.join(st[max(0,i-2):i+3])[:300])
