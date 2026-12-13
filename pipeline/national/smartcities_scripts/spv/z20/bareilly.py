import re,sys,html; sys.path.insert(0,'.')
from c20 import *
h=open('../../../smartcities/raw/spv_bareilly/bareillysmartcity.in_our-projects.html',encoding='utf-8',errors='ignore').read()
src="https://bareillysmartcity.in/our-projects.html"
parts=re.split(r'<h6[^>]*color:#2ebc39;[^>]*>',h)[1:]
P=[];seen=set()
for p in parts:
    title=html.unescape(re.sub(r'<[^>]+>','',p.split('</h6>',1)[0])).strip()
    txt=html.unescape(re.sub(r'<[^>]+>',' ',p))
    s=re.search(r'Start Date:\s*([\d/.-]+)',txt); e=re.search(r'End Date:\s*([\d/.-]+)',txt)
    if not title or title.lower() in seen: continue
    seen.add(title.lower())
    P.append(proj(title,src,start=s.group(1) if s else None,completion=e.group(1) if e else None))
write("Bareilly","bareilly","UP","Bareilly Smart City Limited","https://bareillysmartcity.in/",P,[src],"Project titles with start and end dates from the SPV Our Projects page; no cost, status or contractor published there.")
