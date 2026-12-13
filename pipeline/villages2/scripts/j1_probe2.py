import sys, re, json
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
U = "https://ejalshakti.gov.in/JJM/JJMReports/Physical/Rpt_JJM_VillageWisePWSReport.aspx"
s, u, h = fetch(U)
f = form_fields(h); f["ctl00$CPHPage$ddState"] = "15"; f["ctl00$CPHPage$btnShow"] = "Show"
s, u, h2 = fetch(U, f, {"Referer": U})
f = form_fields(h2); f.pop("ctl00$CPHPage$btnShow", None)
f["__EVENTTARGET"] = "ctl00$CPHPage$rpt$ctl01$lnkCountVillage"; f["__EVENTARGUMENT"] = ""
print(u); s, u, h3 = fetch(u, f, {"Referer": u})
open(out + "/j1_d1.html", "w").write(h3)
print(s, u, len(h3))
for t in tables(h3):
    if len(t) > 5:
        for r in t[:8]: print(r)
        print(len(t))
