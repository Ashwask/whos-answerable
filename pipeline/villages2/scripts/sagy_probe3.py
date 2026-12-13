import sys, re
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
U = "https://saanjhi.dord.gov.in/Sagy1Chart.aspx"
s, u, h = fetch(U)
f = form_fields(h); f["ctl00$ContentPlaceHolder1$btnReport"] = "Report"
s, u2, h2 = fetch(U, f, {"Referer": U})
open(out + "/sagy1_report.html", "w").write(h2)
print(s, u2, len(h2))
for t in tables(h2):
    if len(t) > 2:
        for r in t[:6]: print(r)
        print(len(t))
i = h2.find("Karnataka"); print(h2[i-800:i+600])
