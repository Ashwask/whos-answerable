import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import norm_contractor, scrub
H = os.path.dirname(os.path.abspath(__file__)) + "/../money"
k = json.load(open(H + "/../../kppp/kppp_awards.json"))
SRC = "https://kppp.karnataka.gov.in/ (public JSON: works/search-eproc-tenders + bids/{nitId}/tender-category/WORKS/get-selected-bid-for-lumpsum)"
rows = []
for a in k["awards"]:
    nit, tn, title, dept, loc, dist, pub, ecv, win, sid, bid = a
    raw = scrub(win)
    rows.append({"st": 29, "st_name": "Karnataka", "dt_name": dist, "dept": dept, "office": loc, "tender_no": tn, "nit_id": nit, "title": title,
                 "published": pub, "ecv_rs": ecv, "value_rs": bid, "contractor": norm_contractor(raw), "contractor_raw": raw, "contractor_id": sid,
                 "awarded": None, "status": "official", "source": SRC})
meta = {"source": SRC, "as_of": "2026-12-12", "n": len(rows), "built_from": "kppp/kppp_awards.json (see kppp/README.md)",
        "note": "Sample, not census: top 120 AWARDED works tenders by ECV per district published 2025-04-01 onward (Bengaluru city bodies excluded). value_rs = winning bidValue (usually tax inclusive); ecv_rs = estimate as published. dt_name inferred from office location."}
json.dump({"meta": meta, "rows": rows}, open(H + "/contracts_kppp.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(rows))
