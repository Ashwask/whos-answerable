# Bihar BDOs from BPSM public asset-declaration directory (Year '+Y+'), with GridView paging via the page's own postback.
# Stores only office, cadre, designation, name. Never stores asset details.
import re, json, time
import requests
from bs4 import BeautifulSoup
from fx import *
import sys
Y=sys.argv[1] if len(sys.argv)>1 else '2026'
B=f'https://bpsm.bihar.gov.in/Assets{Y}/AssetDetails.aspx'
sess=requests.Session(); sess.headers.update(UA)
def fetch(u,data=None):
  time.sleep(1.1)
  r=sess.post(u,data=data,timeout=60) if data else sess.get(u,timeout=60)
  return r.text
def parse(html,dn_c):
  s=BeautifulSoup(html,'lxml'); out=[]
  hdr=re.search(r'Year - '+Y+r'\s*([A-Z .()]+?)\s*>\s*RURAL DEVELOPMENT',re.sub(r'\s+',' ',s.get_text(' ')))
  dn=hdr.group(1).strip() if hdr else None
  for tr in s.find_all('tr'):
    if tr.find('tr'): continue
    td=[clean(x.get_text(' ')) for x in tr.find_all('td')]
    if len(td)>=4 and td[2] in ('BLOCK DEVELOPMENT OFFICER','DEPUTY DEVELOPMENT COMMISSIONER','DIRECTOR'):
      out.append({'district':dn,'office':td[0],'cadre':td[1],'designation':td[2],'name':td[3].title()})
  return s,out
rows=[]
for c in range(1,39):
  u=f'{B}?P1=2&P2={c}&P3=33&P4=1'
  h=fetch(u); s,o=parse(h,c); got=o; seenp={1}
  while True:
    pg=re.findall(r"__doPostBack\(&#39;([^&]+?)&#39;,&#39;Page\$(\d+)&#39;",h)
    nxt=[(t,int(p)) for t,p in pg if int(p) not in seenp]
    if not nxt: break
    t,p=min(nxt,key=lambda x:x[1]); seenp.add(p)
    data={i['name']:i.get('value','') for i in s.find_all('input') if i.get('name') and i.get('type') in ('hidden',None,'text')}
    data['__EVENTTARGET']=t; data['__EVENTARGUMENT']=f'Page${p}'
    h=fetch(u,data); s,o=parse(h,c); got+=o
    if p>12: break
  for x in got: x.update({'bpsm_dist_code':c,'source':u,'source_note':'BPSM asset-declaration directory, Year '+Y+', Rural Development Department; paged via the page form'})
  rows+=got
  print(c,got[0]['district'] if got else None,len(got),len(seenp),flush=True)
json.dump(rows,open(D+'/work_bpsm_bdo_'+Y+'.json','w'),ensure_ascii=False)
print(len(rows))
