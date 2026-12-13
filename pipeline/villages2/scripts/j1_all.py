import sys, re, json
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
U = "https://ejalshakti.gov.in/JJM/JJMReports/Physical/Rpt_JJM_VillageWisePWSReport.aspx"
s, u, h = fetch(U)
f = form_fields(h); f["ctl00$CPHPage$ddState"] = "15"; f["ctl00$CPHPage$btnShow"] = "Show"
s, D, h2 = fetch(U, f, {"Referer": U})
open(out + "/state.html", "w").write(h2)
ids = sorted(set(re.findall(r"ctl00\$CPHPage\$rpt\$(ctl\d+)\$lnkCountVillage", h2)))
base = form_fields(h2); base.pop("ctl00$CPHPage$btnShow", None)
for c in ids:
    f = dict(base); f["__EVENTTARGET"] = f"ctl00$CPHPage$rpt${c}$lnkCountVillage"; f["__EVENTARGUMENT"] = ""
    try:
        s, L, h3 = fetch(D, f, {"Referer": D})
        f3 = form_fields(h3); f3.pop("ctl00$btn_PopupImage_close", None)
        f3["ctl00$CPHPage$ddPagrno"] = "0"; f3["__EVENTTARGET"] = "ctl00$CPHPage$ddPagrno"; f3["__EVENTARGUMENT"] = ""
        s, L2, h4 = fetch(L, f3, {"Referer": L})
        open(f"{out}/{c}.html", "w").write(h4)
        n = max((len(t) for t in tables(h4)), default=0)
        print(c, L2[-60:], n, flush=True)
    except Exception as e:
        print(c, "ERR", e, flush=True)
