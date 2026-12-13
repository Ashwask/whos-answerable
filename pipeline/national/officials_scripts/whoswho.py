import json, re, sys, time, os
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pick import isdesg, DESG
from generic import HON
S='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/officials'
UA={'User-Agent':'whos-answerable-civic/0.1 (transparency research)'}
DL=S+'/dl/ww'; os.makedirs(DL,exist_ok=True)
ZP=re.compile(r'(chief executive officer|\bC\.?E\.?O\.?\b|मुख्य कार्यकारी अधिकारी|मुख्य कार्यपालन अधिकारी|ಮುಖ್ಯ ಕಾರ್ಯನಿರ್ವಾಹಕ ಅಧಿಕಾರಿ|district development officer|deputy development commissioner|उप विकास आयुक्त)',re.I)
ZPCTX=re.compile(r'zilla|zila|zilha|\bZ\.?P\.?\b|district panchayat|parishad|panchayat|जिला पंचायत|जिल्हा परिषद|जिला परिषद|ಜಿಲ್ಲಾ ಪಂಚಾಯತ್|district development officer|deputy development commissioner|उप विकास आयुक्त',re.I)
ZPNOT=re.compile(r'smart city|municipal|itda|lahdc|development authority|cantonment|nagar|urban|housing|board|corporation|council|mission|society|hospital|trust|janpad|block|taluk|additional|addl|assistant|deputy chief|dy\.? ?ceo|अतिरिक्त|अपर|उप मुख्य|जनपद',re.I)
def isname(y):
  return HON.search(y) and not DESG.search(y) and not ZP.search(y) and len(y)<70 and not re.search(r'\d{3}|@|\[at\]|minister|governor',y,re.I)
def extract(html):
  s=BeautifulSoup(html,'lxml')
  for t in s(['script','style','nav','noscript','header','footer']): t.decompose()
  st=[x for x in s.stripped_strings if len(x)<160]
  zp=dc=None
  for i,x in enumerate(st):
    win=' '.join(st[i:i+2])
    if not zp and ZP.search(x) and len(x)<120 and ZPCTX.search(win) and not ZPNOT.search(x):
      for j in (i-1,i+1,i-2,i+2):
        if 0<=j<len(st) and isname(st[j]): zp=(st[j],x if ZPCTX.search(x) else x+', '+st[i+1] if i+1<len(st) and ZPCTX.search(st[i+1]) and len(st[i+1])<60 else x); break
    if not dc and isdesg(x) and len(x)<90:
      for j in (i-1,i+1,i-2,i+2):
        if 0<=j<len(st) and isname(st[j]): dc=(st[j],x); break
  return zp,dc
def fetch(url):
  for i in range(2):
    try:
      r=requests.get(url,headers=UA,timeout=30)
      if r.status_code==429 or r.status_code>=500: time.sleep(5); continue
      return r
    except Exception: return None
def run(job):
  code,dom=job
  for path in ('/en/whos-who/','/whos-who/','/en/who-s-who/'):
    r=fetch('https://'+dom+path); time.sleep(1)
    if r is None: return code,None
    if r.status_code!=200: continue
    open(DL+'/'+dom+'.html','w').write(r.text)
    zp,dc=extract(r.text)
    return code,dict(url=r.url,zp=zp,dc=dc,fetched=time.strftime('%Y-%m-%d'))
  return code,dict(url=None)
if __name__=='__main__':
  res_s3=json.load(open(S+'/work/s3_results.json'))
  out=S+'/work/ww_results.json'
  res=json.load(open(out)) if os.path.exists(out) else {}
  jobs=[(c,x['domain']) for c,x in res_s3.items() if x.get('domain') and c not in res]
  with ThreadPoolExecutor(8) as ex:
    for c,v in ex.map(run,jobs):
      if v: res[c]=v
  json.dump(res,open(out,'w'),ensure_ascii=False,indent=0)
  print(len(jobs),sum(1 for v in res.values() if v.get('zp')),sum(1 for v in res.values() if v.get('dc')))
