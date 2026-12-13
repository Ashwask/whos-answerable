import json, re, sys, time, os
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pick import isdesg, DESG
S='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/officials'
UA={'User-Agent':'whos-answerable-civic/0.1 (transparency research)'}
DL=S+'/dl/gen'; os.makedirs(DL,exist_ok=True)
HON=re.compile(r'\b(shri|smt|sri|dr|ms|mr|mrs|sh|kumari|miss|thiru|tmt|km)\b\.?|\bI\.?\s?A\.?\s?S\b|\b(ACS|PCS|HCS|RAS|OAS|WBCS|KAS|MCS|JKAS|NCS|SCS|TCS|APCS|HPAS|DANICS|MPCS|MCS|AJKS)\b|श्री|सुश्री|डॉ|ଶ୍ରୀ|শ্রী',re.I)
def textpick(html):
  s=BeautifulSoup(html,'lxml')
  for t in s(['script','style','nav','noscript']): t.decompose()
  st=[x for x in s.stripped_strings if len(x)<120]
  for i,x in enumerate(st):
    if isdesg(x) and len(x)<90:
      for j in (i-1,i+1,i-2,i+2):
        if 0<=j<len(st):
          y=st[j]
          if HON.search(y) and not DESG.search(y) and len(y)<70 and not re.search(r'minister|governor|chief|\d{4}',y,re.I):
            return y,x
  return None
def fetch(url):
  for i in range(2):
    try:
      r=requests.get(url,headers=UA,timeout=40)
      if r.status_code==429 or r.status_code>=500: time.sleep(5); continue
      return r
    except Exception: return None
def run(job):
  code,urls=job
  for u in urls:
    r=fetch(u); time.sleep(1)
    if not r or r.status_code!=200: continue
    open(DL+'/'+re.sub(r'[^a-z0-9.]','_',u.lower())+'.html','w').write(r.text)
    p=textpick(r.text)
    if p: return code,dict(url=r.url,name=p[0],post=p[1],fetched=time.strftime('%Y-%m-%d'))
  return code,dict(url=None,tried=urls)
if __name__=='__main__':
  jobs=json.load(open(sys.argv[1])); out=sys.argv[2]
  res=json.load(open(out)) if os.path.exists(out) else {}
  todo=[(c,u) for c,u in jobs.items() if not res.get(c,{}).get('name')]
  with ThreadPoolExecutor(8) as ex:
    for c,v in ex.map(run,todo): res[c]=v
  json.dump(res,open(out,'w'),ensure_ascii=False,indent=0)
  print(len(jobs),sum(1 for c in jobs if res.get(c,{}).get('name')))
