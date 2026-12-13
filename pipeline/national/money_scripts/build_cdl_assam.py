import json, os, sys, re, collections
sys.path.insert(0, os.path.dirname(__file__))
from common import norm_contractor, scrub
H = os.path.dirname(os.path.abspath(__file__)) + "/../money"
d = json.load(open(H + "/raw/cdl_assam/x/package.json"))
SRC = "https://github.com/CivicDataLab/assam-tenders-data/tree/main/data/ProcessedData/ocds-mapped-data/current"
def first(x): return x[0] if isinstance(x, list) and x else (x if isinstance(x, dict) else {})
rows = []
for r in d["releases"]:
    aws = r.get("awards") or []
    if not aws: continue
    t = first(r.get("tender")); buyer = first(r.get("buyer")).get("name")
    loc = None
    for it in t.get("items") or []:
        for a in it.get("deliveryAddresses") or []:
            loc = loc or (a.get("streetAddress") if a.get("streetAddress") and "Work Item" not in a.get("streetAddress") else None)
    tv = first(t.get("value")).get("amount")
    for a in aws:
        sup = a.get("suppliers") or [{}]
        for s in sup:
            raw = scrub(s.get("name"))
            rows.append({"st": 18, "st_name": "Assam", "dt_name": loc, "dept": buyer, "procuring_entity": first(t.get("procuringEntity")).get("name"),
                "tender_id": t.get("id"), "ocid": r.get("ocid"), "title": scrub(t.get("title")), "fiscal_year": t.get("fiscalYear"),
                "tender_value_rs": tv, "value_rs": first(a.get("value")).get("amount"),
                "contractor": norm_contractor(raw), "contractor_raw": raw, "contractor_id": s.get("id"),
                "awarded": first(a.get("contractPeriod")).get("startDate"), "status": "official", "source": SRC})
meta = {"source": SRC, "publisher": "CivicDataLab (data from Finance Department, Government of Assam bulk dump; OCDS 1.1)", "licence": "ODbL 1.0 (datasets), per repository README; attribution to CivicDataLab and share-alike apply",
        "as_of": "2026-12-12", "package_published": d.get("publishedDate"), "releases": len(d["releases"]), "n": len(rows),
        "note": "Only releases with an awards block (5,258 of 43,669 tenders FY2016-17 to 2022-23). dt_name is the tender item delivery location text, not a matched LGD district. awarded = contract start date."}
json.dump({"meta": meta, "rows": rows}, open(H + "/contracts_cdl_assam.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(rows), collections.Counter(r["fiscal_year"] for r in rows).most_common(), len({r["contractor"] for r in rows}))
