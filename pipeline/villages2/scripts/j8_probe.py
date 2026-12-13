import sys, re, json
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
U = "https://ejalshakti.gov.in/JJM/JJMReports/Physical/JJMRep_HarGharJalVillage.aspx"
s, u, h = fetch(U)
f = form_fields(h); f["ctl00$CPHPage$ddState"] = "15"; f["ctl00$CPHPage$ddFinyear"] = "2026-2027"; f["ctl00$CPHPage$btnShow"] = "Show"
s, D, h2 = fetch(U, f, {"Referer": U})
open(out + "/state.html", "w").write(h2)
print(D)
for t in tables(h2):
    if len(t) > 5:
        for r in t[:6]: print(r)
        print(len(t))
print(sorted(set(re.findall(r"ctl00\$CPHPage\$rpt\$ctl01\$(\w+)", h2))))
print(re.findall(r'<form[^>]*>', h2))
