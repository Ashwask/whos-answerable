import re,sys; sys.path.insert(0,'.')
from c20 import *
t=open('/dev/stdin').read()
src="https://agartalasmartcity.tripura.gov.in/pancity"
t=t[t.index('Below are the Pan'):t.index('PAN City gallery')]
P=[];sec=None
for l in t.split('\n')[1:]:
    l=l.strip()
    if not l: continue
    if l.startswith('•'):
        b=l.lstrip('• ').strip()
        m=re.search(r'SCP Cost\s*-?\s*([\d.]+)\s*Cr',b)
        title=re.sub(r'\s*\(.*$','',b) if '(' in b else b
        P.append(proj(title,src,sector=sec,cost=cr(m.group(1)+' Cr') if m else None))
    else: sec=l.split(':')[0]
write("Agartala","agartala","TR","Agartala Smart City Limited","https://agartalasmartcity.tripura.gov.in/",P,[src,"https://agartalasmartcity.tripura.gov.in/area-based-developement"],"PAN City component list from the SPV site; cost_rs is the Smart City Proposal (SCP) cost published per component, not a sanctioned or contract value, and no status or contractor is given. The ABD projects page had no content on fetch.")
