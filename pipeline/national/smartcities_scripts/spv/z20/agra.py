import re,sys; sys.path.insert(0,'.')
from c20 import *
t=open('../../../smartcities/raw/spv_agra/projects.txt').read()
t=t.split('\nProjects\n',2)[-1]
src="https://agrasmartcity.in/projects/"
P=[]
blocks=re.split(r'\n(?=\d+(?:\([a-z]\))?\. )',t)
for b in blocks:
    lines=[l.strip() for l in b.strip().split('\n')]
    m=re.match(r'\d+(?:\([a-z]\))?\. (.*)',lines[0])
    if not m or 'Project Cost' not in b: continue
    f={}
    for l in lines[1:]:
        if ':' in l:
            k,v=l.split(':',1); f[k.strip()]=v.strip()
    P.append(proj(m.group(1),src,cost=cr(f.get('Project Cost')),status=f.get('Current Status'),contractor=re.sub(r'^M/s\.?\s*','',f.get('Contractor Name','')) or None,completion=f.get('Completed in')))
write("Agra","agra","UP","Agra Smart City Limited","https://agrasmartcity.in/",P,[src],"Project list with cost, status, contractor and completion year from the SPV Projects page. Smart Health Center row is PPP mode so cost is null.")
