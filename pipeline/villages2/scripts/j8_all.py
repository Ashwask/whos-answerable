import sys, re, json
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]; limit = int(sys.argv[3])
from fetchlib import *
U = "https://ejalshakti.gov.in/JJM/JJMReports/Physical/JJMRep_HarGharJalVillage.aspx"
s, u, h = fetch(U)
f = form_fields(h); f["ctl00$CPHPage$ddState"] = "15"; f["ctl00$CPHPage$ddFinyear"] = "2026-2027"; f["ctl00$CPHPage$btnShow"] = "Show"
s, D, h2 = fetch(U, f, {"Referer": U})
ids = sorted(set(re.findall(r"ctl00\$CPHPage\$rpt\$(ctl\d+)\$lblHabitation_Coverage", h2)))[:limit]
base = form_fields(h2); base.pop("ctl00$CPHPage$btnShow", None)
for c in ids:
    f = dict(base); f["__EVENTTARGET"] = f"ctl00$CPHPage$rpt${c}$lblHabitation_Coverage"; f["__EVENTARGUMENT"] = ""
    try:
        s, L, h3 = fetch(D, f, {"Referer": D})
        if 'ddPagrno' in h3:
            f3 = form_fields(h3); f3.pop("ctl00$btn_PopupImage_close", None)
            f3["ctl00$CPHPage$ddPagrno"] = "0"; f3["__EVENTTARGET"] = "ctl00$CPHPage$ddPagrno"; f3["__EVENTARGUMENT"] = ""
            s, L, h3 = fetch(L, f3, {"Referer": L})
        open(f"{out}/{c}.html", "w").write(h3)
        ts = [t for t in tables(h3) if len(t) > 2]
        print(c, L[-80:], [len(t) for t in ts], ts[0][:3] if ts else None, flush=True)
    except Exception as e:
        print(c, "ERR", e, flush=True)
