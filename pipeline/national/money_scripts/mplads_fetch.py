import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from polite import Client
OUT = os.path.join(os.path.dirname(__file__), "../money/raw/mplads")
B = "https://mplads.mospi.gov.in/rest/PreLoginDashboardData"
c = Client(interval=1.5, timeout=180, headers={"Content-Type": "application/json; charset=utf-8",
     "Referer": "https://mplads.mospi.gov.in/digigov/dashboard.html"})
KEYS = ["Allocated Limit for Hon'ble MPs", "Expenditure on Completed and On-going Works as on Date",
        "Works Recommended", "Works Completed", "Works Sanctioned", "Amount consented for Calamity"]
for combo, tag in [("0,0,0,2,7", "ls18"), ("0,0,0,1,1", "rs_sitting")]:
    tiles = c.post(f"{B}/getTilesData", content=json.dumps({"uname": combo}))
    open(f"{OUT}/tiles_{tag}.json", "wb").write(tiles.content)
    for i, k in enumerate(KEYS):
        fn = f"{OUT}/rep_{tag}_{i}.json"
        if os.path.exists(fn) and os.path.getsize(fn) > 10: continue
        r = c.post(f"{B}/getTilesReportData", content=json.dumps({"combo": combo, "key": k}))
        print(tag, i, r.status_code, len(r.content), flush=True)
        open(fn, "wb").write(r.content)
