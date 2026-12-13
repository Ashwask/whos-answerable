# Gap 1: RTI 4(1)(b) disclosures from district portals: PIO tables + 4(1)(b) document index + officer directories inside text PDFs.
import json, re, os, sys, glob, subprocess
from urllib.parse import urljoin, urlparse
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from fx import *
from bdo import looks_name, HON
O=N+'/officials'
PIO=re.compile(r'public information officer|\bS?PIO\b|appellate authority|लोक सूचना अधिकारी|जन सूचना अधिकारी|अपीलीय|माहिती अधिकारी|ಸಾರ್ವಜನಿಕ ಮಾಹಿತಿ ಅಧಿಕಾರಿ|பொது தகவல் அலுவலர்|പബ്ലിക് ഇൻഫർമേഷൻ',re.I)
DOC=re.compile(r'4\s*\(\s*1\s*\)\s*\(?\s*b|suo[\s-]*mo|proactive|pro-active|rti manual|information handbook|17\s*(bindu|points|manuals)|मैनुअल|स्वतः प्रकटन|धारा\s*4',re.I)
def page_scan(html,url):
  s=BeautifulSoup(html,'lxml')
  for t in s(['script','style','noscript','nav','header','footer']): t.decompose()
  pios=[]; docs=[]
  for tr in s.find_all('tr'):
    if not tr.find('td'): continue
    cells=[clean(c.get_text(' ')) for c in tr.find_all(['td','th'])]
    if len(cells)<2: continue
    rowtxt=' '.join(cells)
    if DOC.search(rowtxt) or re.search(r'4\s*\(1\)|section\s*4',rowtxt,re.I):
      for a in tr.find_all('a',href=True):
        u=urljoin(url,a['href'])
        if re.search(r'\.pdf($|\?)',u,re.I): docs.append({'title':scrub(rowtxt)[:200],'doc_url':u,'found_on':url})
    j=next((i for i,c in enumerate(cells) if PIO.search(c) and len(c)<200),None)
    if j is None: continue
    nm=next((c for i,c in enumerate(cells) if i!=j and looks_name(c) and not re.match(r'(s\.? ?no|sl)',c,re.I)),None)
    other=[scrub(c) for i,c in enumerate(cells) if i!=j and c!=nm and c and not re.fullmatch(r'\d+\.?',c) and len(c)<150]
    pios.append({'role':scrub(cells[j]),'name':scrub(nm) if nm else None,'office_or_designation':[o for o in other if o][:3],'source':url})
  for a in s.find_all('a',href=True):
    t=clean(a.get_text(' ')); h=a['href']
    if DOC.search(t) or DOC.search(h):
      u=urljoin(url,h)
      if re.search(r'\.pdf($|\?)',u,re.I) or 'uploads' in u: docs.append({'title':scrub(t)[:200],'doc_url':u,'found_on':url})
  return pios,docs
def run(job):
  code,dom=job
  pages=[]
  for p in ['/rti/','/en/rti/','/document-category/rti/','/en/document-category/rti/','/right-to-information/']:
    r=get(f'https://{dom}{p}',sub='bdo',timeout=30)
    if r and r.status_code==200: pages.append(r)
  P=[];Dd=[]
  for r in pages:
    a,b=page_scan(r.text,r.url); P+=a; Dd+=b
  # follow one level: document-category pages linked from rti page
  return code,{'domain':dom,'pios':P,'docs':list({d['doc_url']:d for d in Dd}.values())}
if __name__=='__main__':
  s3=json.load(open(O+'/work/s3_results.json'))
  jobs=[(c,v['domain']) for c,v in s3.items() if v.get('domain')]
  out=D+'/work_rti.json'
  res=json.load(open(out)) if os.path.exists(out) else {}
  jobs=[j for j in jobs if j[0] not in res]
  n=0
  with ThreadPoolExecutor(10) as ex:
    for c,v in ex.map(run,jobs):
      res[c]=v; n+=1
      if n%50==0: json.dump(res,open(out,'w'),ensure_ascii=False); print(n,flush=True)
  json.dump(res,open(out,'w'),ensure_ascii=False)
  print('done',len(res),sum(len(v['pios']) for v in res.values()),sum(len(v['docs']) for v in res.values()))
