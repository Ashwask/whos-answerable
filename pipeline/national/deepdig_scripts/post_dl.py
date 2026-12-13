import re, json, os, subprocess
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from fx import *
PD=D+'/dl/postings_pdf'; os.makedirs(PD,exist_ok=True)
def pdftext(url,name):
  p=f'{PD}/{name}.pdf'
  if not os.path.exists(p):
    r=get(url,sub='post',timeout=60)
    if not r or r.status_code!=200 or not r.content.startswith(b'%PDF'): return None
    open(p,'wb').write(r.content)
  return subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout
# Gujarat
B='https://gad.gujarat.gov.in/personnel/'
s=BeautifulSoup(get(B,sub='post').text,'lxml')
gj=[]
for a in s.find_all('a',href=True):
  x=clean(a.get_text(' '))
  if 'DisplayNews' in a['href'] and re.search(r'IAS',x) and re.search(r'transfer|posting|appointment',x,re.I):
    gj.append((x,urljoin(B,a['href'])))
docs=[]
for x,u in gj:
  r=get(u,sub='post');
  if not r: continue
  for h in re.findall(r'href="([^"]+\.pdf)"',r.text,re.I):
    pu=urljoin(u,h); nm='gj_'+re.sub(r'\W','_',pu.split('/')[-1])[:60]
    t=pdftext(pu,nm); docs.append({'title':x,'page':u,'pdf':pu,'chars':len(t or ''),'file':nm})
json.dump(docs,open(D+'/work_gj_orders.json','w'),ensure_ascii=False,indent=0)
print(len(gj),len(docs),sum(1 for d in docs if d['chars']>200))
