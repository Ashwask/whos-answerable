import sys, re, html
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
u="http://www.nsscdcl.org/Projects.jsp"
t=open(BASE+"/raw/spv_nagpur/projects.html",errors="ignore").read()
P=[]
for tr in re.findall(r"<tr.*?</tr>",t,re.S):
    c=[html.unescape(re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",x))).strip() for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>",tr,re.S)]
    if len(c)>=4 and c[1].startswith("MAH"):
        P.append(proj(f"{c[2]} ({c[1]})",u,status=c[-1]))
for p in P: print(p["title"],"|",p["status"])
write("Nagpur","nagpur","MH","Nagpur Smart City and Sustainable Development Corporation Limited","http://www.nsscdcl.org",P,[u],
"9 projects (ID, name, status) from the 'Projects under Nagpur Smart City' page on nsscdcl.org; HTTPS failed certificate verification so the site's plain HTTP page was read; no cost or contractor published there.")
