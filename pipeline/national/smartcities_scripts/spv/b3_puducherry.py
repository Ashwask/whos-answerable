import sys; sys.path.insert(0,'.')
from b3_common import *
src='https://pondicherrysmartcity.in/work-order-issued.php'
t=open(BASE+'/raw/spv_puducherry/work_order.html',encoding='utf-8',errors='ignore').read()
P=[]
for r in rows(t):
    if len(r)>=4 and r[0].isdigit():
        P.append(proj(r[1],src,cost=crore(r[2]),status='Work Order Issued',agency=r[3] or None))
write('puducherry',dict(city='Puducherry',slug='puducherry',st_abbr='PY',spv='Puducherry Smart City Development Limited',spv_url='https://pondicherrysmartcity.in/',projects=P,source_urls=[src],note=f'{len(P)} rows from the PSCDL "Work Order Issued" table (name, cost in Rs crore, implementing agency); status is the page heading. No contractor or dates on the page; page states no as-of date, so fetch date used.'))
for p in P[:3]+P[-2:]: print(p['title'][:80],p['cost_rs'],p['agency'])
