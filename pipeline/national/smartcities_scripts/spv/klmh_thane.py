import sys, re, html
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
R=BASE+"/raw/spv_thane/"
seen={}; 
for f,u in [("cat.html","https://thanesmartcity.in/category/projects/"),("cat2.html","https://thanesmartcity.in/category/projects/page/2/"),("cat3.html","https://thanesmartcity.in/category/projects/page/3/")]:
    t=open(R+f,errors="ignore").read()
    for a,b in re.findall(r'<h2 class="entry-title">.*?<a href="(https://thanesmartcity.in/[^"]+)" title="([^"]+)"',t,re.S):
        if a not in seen: seen[a]=(html.unescape(b),u)
P=[proj(t,a) for a,(t,u) in seen.items()]
for p in P: print(p["title"])
write("Thane","thane","MH","Thane Smart City Limited","https://thanesmartcity.in",P,["https://thanesmartcity.in/category/projects/","https://thanesmartcity.in/fund-statement/"],
"Project names only from the thanesmartcity.in Projects category (each row's source is its project page); no cost/status/contractor tables found; tender list pages were empty and the latest fund statement (29 Feb 2024) gives only aggregate fund utilisation.")
