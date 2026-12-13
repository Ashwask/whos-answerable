import sys, re, html
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
u="https://nashiksmartcity.in/home-projectdashboard"
t=open(BASE+"/raw/spv_nashik/dash.html",errors="ignore").read()
tb=re.findall(r"<table.*?</table>",t,re.S)[0]
P=[]
for tr in re.findall(r"<tr.*?</tr>",tb,re.S)[1:]:
    c=[html.unescape(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",x))).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",tr,re.S)]
    if len(c)>=4:
        P.append(proj(f"{c[0]} (funding: {c[2]})",u,cost_rs=cr(c[3]),status=c[1]))
for p in P: print(p["title"],p["cost_rs"],p["status"])
write("Nashik","nashik","MH","Nashik Municipal Smart City Development Corporation Limited","https://nashiksmartcity.in",P,[u,"https://nashiksmartcity.in/project/completed","https://nashiksmartcity.in/project/underexcution"],
"21 projects with status, funding type and cost (Rs crore) from the NMSCDCL project dashboard on nashiksmartcity.in; no contractor data; tender-in-progress page was empty.")
