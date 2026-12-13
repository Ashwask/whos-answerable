import json, re, sys, time, os, hashlib, threading, unicodedata
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup
S='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/officials'
UA={'User-Agent':'whos-answerable-civic/0.1 (transparency research)'}
DL=S+'/dl/s3'; os.makedirs(DL,exist_ok=True)
master=json.load(open(S+'/work/master.json'))
DOM=json.load(open(S+'/work/domains.json'))
for c,h in DOM.items(): master[c]['domains']=[h]
cache_path=S+'/work/s3_results.json'
res=json.load(open(cache_path)) if os.path.exists(cache_path) else {}
lock=threading.Lock()
DESG=re.compile(r'collector|district magistrate|deputy commissioner|\bD\.?M\.?\b|\bD\.?C\.?\b|district development commissioner|जिलाधिकारी|जिला ?धिकारी|कलेक्टर|जिल्हाधिकारी|उपायुक्त|जिला दण्डाधिकारी|जिला दंडाधिकारी|ಜಿಲ್ಲಾಧಿಕಾರಿ|ಉಪ ಆಯುಕ್ತ|மாவட்ட ஆட்சித்|కలెక్టర్|ജില്ലാ കളക്ടർ|জেলা|ଜିଲ୍ଲାପାଳ|કલેક્ટર',re.I)
NOTDC=re.compile(r'additional|addl|\badc\b|joint|assistant|sub[- ]?divisional|minister|superintendent of police|\bSP\b|chief executive|\bCEO\b|guardian|in-?charge minister|commissioner of police|divisional commissioner|deputy development|अपर|अतिरिक्त|सहायक|मुख्य विकास|मंत्री|पुलिस',re.I)
def slugs(name):
  out=[]
  n=unicodedata.normalize('NFKD',name).lower()
  n=re.sub(r'\(.*?\)','',n)
  base=re.sub(r'[^a-z0-9]','',n)
  out.append(base)
  first=re.split(r'[^a-z0-9]+',n.strip())[0]
  if first and first!=base: out.append(first)
  return out
def cands(d):
  names=[d['dt_name']]+([d['alt']] if d.get('alt') and d['alt']!=d['dt_name'] else [])+d.get('extra',[])
  doms=[]
  for nm in names:
    for s in slugs(nm):
      for suf in ('.nic.in','.gov.in'):
        x=s+suf
        if x not in doms: doms.append(x)
  return d['domains'] if d.get('domains') else doms
def get(url):
  for i in range(2):
    try:
      r=requests.get(url,headers=UA,timeout=40,allow_redirects=True)
      if r.status_code in (429,) or r.status_code>=500:
        time.sleep(3); continue
      return r
    except requests.exceptions.SSLError as e:
      return None
    except Exception as e:
      return None
  return None
def parse(html):
  s=BeautifulSoup(html,'lxml')
  boxes=[]
  for b in s.select('.box-1, .khowMinisterBox'):
    n=b.select_one('.Pname'); dg=b.select_one('.Pdesg')
    if n and dg:
      t=(n.get_text(' ',strip=True),dg.get_text(' ',strip=True))
      if t not in boxes: boxes.append(t)
  return boxes
import sys as _s; _s.path.insert(0,'/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/officials_scripts')
from pick import pick as pick2
def _oldpick(boxes):
  for n,dg in boxes:
    if DESG.search(dg) and not NOTDC.search(dg): return n,dg
  return None
def run(code):
  d=master[code]
  if code in res and (res[code].get('name') or (res[code].get('domain') and len(sys.argv)<3)): return
  tried=[]
  for dom in cands(d):
    for path in ('/en/','/'):
      url='https://'+dom+path
      r=get(url); tried.append(url)
      if r is None: break
      if r.status_code!=200: continue
      txt=r.text
      if 's3waas' not in txt and 'profile-style1' not in txt:
        break
      boxes=parse(txt)
      p=pick2(boxes)
      fn=DL+'/'+dom+path.replace('/','_')+'.html'
      open(fn,'w').write(txt)
      if p:
        with lock: res[code]=dict(domain=dom,url=r.url,name=p[0],post=p[1],boxes=boxes,fetched=time.strftime('%Y-%m-%d'))
        return
      else:
        with lock: res[code]=dict(domain=dom,url=r.url,name=None,boxes=boxes,fetched=time.strftime('%Y-%m-%d'))
      time.sleep(1)
    if code in res and res[code].get('domain'): return
  with lock:
    if code not in res: res[code]=dict(domain=None,tried=tried)
codes=[c for c in master if (len(sys.argv)<2 or master[c]['abbr'] in sys.argv[1].split(','))]
with ThreadPoolExecutor(8) as ex: list(ex.map(run,codes))
json.dump(res,open(cache_path,'w'),ensure_ascii=False,indent=0)
ok=sum(1 for c in codes if res.get(c,{}).get('name')); site=sum(1 for c in codes if res.get(c,{}).get('domain'))
print('codes',len(codes),'site',site,'named',ok)
