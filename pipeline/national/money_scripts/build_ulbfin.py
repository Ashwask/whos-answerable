import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import pandas as pd
from common import LGD, NAME
SP = os.path.dirname(os.path.abspath(__file__)) + "/.."
d = pd.read_parquet(SP + "/../cityfin/cf.parquet").drop(columns=["geometry"])
YRS = ["2015_16","2016_17","2017_18","2018_19","2019_20","2020_21","2021_22","2022_23","2023_24","2024_25"]
LINE = ["tax_revenue","assigned_revenue","rental_income","fee_user_charges","sale_hire_charges","revenue_grants","income_from_investment","interest_earned","other_income",
        "establishment_exp","administrative_exp","operation_maintenance_exp","interest_finance_exp","programme_exp","revenue_grants_exp","depreciation","total_income","total_expenditure","net_surplus"]
def v(x):
    if x is None or (isinstance(x, float) and math.isnan(x)): return None
    return round(float(x))
SRC = "https://cityfinance.in/ (via bharatlas cityfinance_ulbs, urbanmorph/geodata CityFinance_ULBs.parquet)"
counts = {}
for ab, g in d.groupby("cf_state"):
    st = "DN" if ab in ("DD", "DN") else ab
    rows = []
    for _, r in g.sort_values("cf_ulb_name").iterrows():
        rows.append({"ulb": r.cf_lgd_code or None, "ulb_census": r.cf_census_code or None, "cf_ulb_id": r.cf_ulb_id, "name": r.cf_ulb_name, "type": r.cf_ulb_type,
            "st": LGD[st], "st_name": NAME[st], "dt_census2011": int(r.distcode) if str(r.distcode).isdigit() else None, "dt_name": (r.distnm or "").strip() or None,
            "population": v(r.cf_population), "fy": r.fy, **{k: v(r[k]) for k in LINE},
            "income_series": [v(r["total_income_" + y]) for y in YRS], "expenditure_series": [v(r["total_expenditure_" + y]) for y in YRS],
            "status": "official", "source": SRC, "as_of": "2026-12-12"})
    meta = {"source": SRC, "licence": "GODL-India (CityFinance states no licence; treated as GODL-India by bharatlas)", "units": "rupees, as published by CityFinance (NMAM line items)",
            "series_years": [y.replace("_", "-") for y in YRS], "fy": "latest year with figures per ULB", "n": len(rows), "as_of": "2026-12-12",
            "note": "Only ULBs matched to a Swachh Bharat Mission polygon by bharatlas. ulb = LGD local body code from CityFinance; dt_census2011 is the Census 2011 district code carried by SBM, not LGD."}
    json.dump({"meta": meta, "ulbs": rows}, open(f"{SP}/money/ulbfin_{st}.json", "w"), ensure_ascii=False, separators=(",", ":"))
    counts[st] = counts.get(st, 0) + len(rows)
print(json.dumps(counts), sum(counts.values()))
