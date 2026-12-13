import sys, re, html
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
u="https://gwaliorsmartcity.org/smart-city-vision/list-of-projects-as-per-smart-city-proposal-gwalior/"
t=open(BASE+"/raw/spv_gwalior/list.html",errors="ignore").read()
P=[]
for tb in re.findall(r"<table.*?</table>",t,re.S):
    area=None; mod=None
    for tr in re.findall(r"<tr.*?</tr>",tb,re.S):
        c=[html.unescape(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",x))).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",tr,re.S)]
        c=[re.sub(r"^(\w) (\w)",r"\1\2",x) for x in c]
        if len(c)>=3 and c[0].isdigit():
            try: cost=cr(c[2])
            except: cost=None
            P.append(proj(c[1],u,sector=(area+": "+mod) if mod else area,cost_rs=cost))
        elif len(c)>=2 and c[0]=="" and c[1]:
            if c[1] in ("Area Based Development (ABD)","Pan City"): area=c[1]; mod=None
            else: mod=c[1]
for p in P[:3]+P[-2:]: print(p)
write("Gwalior","gwalior","MP","Gwalior Smart City Development Corporation Limited","https://gwaliorsmartcity.org",P,[u],
"71 projects with cost (Rs crore) as listed in the Smart City Proposal (SCP) on gwaliorsmartcity.org; these are proposal-stage costs, not execution status, and no contractor or status data is published there.")
