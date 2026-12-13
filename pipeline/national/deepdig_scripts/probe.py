import sys, re
from concurrent.futures import ThreadPoolExecutor
from fx import *
def one(u):
  r=get(u,sub='probe',timeout=20)
  if r is None: return u,'NONE','',[]
  t=r.text
  title=re.search(r'<title[^>]*>(.*?)</title>',t,re.S)
  links=sorted(set(re.findall(r'href="([^"#]+)"',t)))
  return u,r.status_code,(title.group(1).strip()[:80] if title else '')+' | '+r.url,links
pat=re.compile(sys.argv[1],re.I) if len(sys.argv)>1 and not sys.argv[1].startswith('http') else None
us=[a for a in sys.argv[1:] if a.startswith('http')]
with ThreadPoolExecutor(8) as ex:
  for u,s,t,l in ex.map(one,us):
    print(s,u,'::',t,len(l))
    if pat: print('   ',[x for x in l if pat.search(x)][:40])
