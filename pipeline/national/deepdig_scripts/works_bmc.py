import re, json, os, subprocess
from bs4 import BeautifulSoup
from urllib.parse import quote
from fx import *
WD=D+'/dl/works_pdf'; os.makedirs(WD,exist_ok=True)
r=get('https://www.bmc.gov.in/public-disclosure/475',sub='works')
s=BeautifulSoup(r.text,'lxml')
docs=[]
for a in s.find_all('a',href=True):
  t=clean(a.get_text(' '))
  if 'cms.bhubaneswarone.in' in a['href'] and re.search(r'standing committee|corporation',t,re.I) and re.search(r'2025|2026',t):
    docs.append((t,a['href']))
res=[]
for i,(t,u) in enumerate(docs):
  p=f'{WD}/bmc_{i:02d}.pdf'
  if not os.path.exists(p):
    rr=get(quote(u,safe=':/?=&%'),sub='works',timeout=90)
    if not rr or not rr.content.startswith(b'%PDF'): print('fail',t); continue
    open(p,'wb').write(rr.content)
  txt=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True).stdout
  npg=txt.count('\f')+1
  res.append({'title':t,'url':u,'file':p,'chars':len(txt.strip()),'pages':npg})
  print(len(txt.strip()),npg,t)
json.dump(res,open(D+'/work_bmc_docs.json','w'),ensure_ascii=False)
