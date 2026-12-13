# Bihar BDOs from BPSM (Bihar Prashasnik Sudhar Mission) public asset-declaration directory, Year 2026, Rural Development Dept.
# Stores only office, designation, name. Never stores asset details.
import re, json
from bs4 import BeautifulSoup
from fx import *
B='https://bpsm.bihar.gov.in/Assets2026/AssetDetails.aspx'
rows=[]
for c in range(1,39):
  u=f'{B}?P1=2&P2={c}&P3=33&P4=1'
  rr=get(u,sub='bpsm',timeout=40)
  if not rr: continue
  s=BeautifulSoup(rr.text,'lxml')
  hdr=re.search(r'Year - 2026\s*([A-Z .()]+?)\s*>\s*RURAL DEVELOPMENT',re.sub(r'\s+',' ',s.get_text(' ')))
  dn=hdr.group(1).strip() if hdr else None
  for tr in s.find_all('tr'):
    if tr.find('tr'): continue
    td=[clean(x.get_text(' ')) for x in tr.find_all('td')]
    if len(td)>=4 and td[2] in ('BLOCK DEVELOPMENT OFFICER','DEPUTY DEVELOPMENT COMMISSIONER','DIRECTOR'):
      rows.append({'district':dn,'bpsm_dist_code':c,'office':td[0],'cadre':td[1],'designation':td[2],'name':td[3].title(),'source':u})
  print(c,dn,sum(1 for x in rows if x['bpsm_dist_code']==c),flush=True)
json.dump(rows,open(D+'/work_bpsm_bdo.json','w'),ensure_ascii=False)
print(len(rows))
