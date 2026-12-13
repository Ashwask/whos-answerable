import sys, re, html
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
R = BASE + "/raw/spv_thiruvananthapuram/"
P = []; srcs = []
for f, st in [("completed-projects", "Completed"), ("ongoing-projects", "Ongoing")]:
    url = "https://smartcitytvm.in/index.php/projects/" + f; srcs.append(url)
    t = open(R + f + ".html", errors="ignore").read()
    for tr in re.findall(r"<tr.*?</tr>", t, re.S):
        cells = [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c))).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if len(cells) < 4 or not re.match(r"KER", cells[1].replace(" ", "")): continue
        cost = cells[3].replace(" ", "")
        try: c = cr(cost)
        except: c = None
        title = cells[2]
        P.append(proj(f"{title} ({cells[1].replace(' ','')})", url, cost_rs=c, status=st))
for p in P: print(p["cost_rs"], p["status"], p["title"])
write("Thiruvananthapuram", "thiruvananthapuram", "KL", "Smart City Thiruvananthapuram Limited", "https://smartcitytvm.in", P, srcs,
 "Completed and ongoing project tables (project ID, name, cost in crore; ongoing column labelled SCM) scraped from smartcitytvm.in; pages carry no as-of date so fetch date used; no contractor fields published.")
