import sys, re, json
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
U = "https://ejalshakti.gov.in/JJM/JJMReports/Physical/Rpt_JJM_VillageWisePWSReport.aspx"
s, u, h = fetch(U)
f = form_fields(h); f["ctl00$CPHPage$ddState"] = "15"; f["ctl00$CPHPage$btnShow"] = "Show"
s, u, h2 = fetch(U, f, {"Referer": U})
open(out + "/j1_state.html", "w").write(h2)
for t in tables(h2):
    if len(t) > 5:
        for r in t[:8]: print(r)
        print(len(t))
print(sorted(set(re.findall(r"__doPostBack\(&#39;([^&]+)&#39;", h2)))[:10])
print(re.findall(r'href="([^"]+)"', h2)[-40:])
