import csv, glob, io, json, os, re, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from common import LGD, NAME, st_abbr
H = os.path.dirname(os.path.abspath(__file__)) + "/../money"
D = H + "/raw/pmgsy/states"
SRC = "https://pmgsy.dord.gov.in/WorkAwardedArea/WorkAwarded/TendAgrDetailsLayout"
def f(x):
    try: return float(str(x).replace(",", ""))
    except: return None
rows, cov = [], {}
for fn in sorted(glob.glob(D + "/awarded_*.csv")):
    sid = int(re.search(r"_(\d+)\.csv", fn).group(1)); txt = open(fn, encoding="utf-8", errors="replace").read()
    if not txt.strip(): cov[sid] = 0; continue
    rd = csv.DictReader(io.StringIO(txt)); n = 0
    for r in rd:
        if not r.get("IMS_PACKAGE_ID") or not r.get("MAST_STATE_NAME"): continue
        stn = r["MAST_STATE_NAME"].strip(); ab = st_abbr(stn.replace("Keralam", "Kerala").replace(" (UT)", "")) 
        sc = f(r.get("SANCTION_PACKAGE_COST")); ag = f(r.get("AGREEMENT_AMOUNT"))
        rows.append({"st": LGD.get(ab) if ab else None, "st_name": NAME.get(ab, stn) if ab else stn, "dt_name": r["MAST_DISTRICT_NAME"].strip(), "block": r["MAST_BLOCK_NAME"].strip(),
            "dept": "PMGSY (state rural roads agency, per OMMAS)", "package": r["IMS_PACKAGE_ID"].strip(), "work_type": r.get("WORK_TYPE"), "title": r["WORK_NAME"].strip(),
            "sanction_year": r.get("IMS_YEAR"), "batch": r.get("IMS_BATCH"), "awarded": r.get("SANCTION_YEAR") or None,
            "length_km": f(r.get("WORK_LENGTH")), "value_rs": round(sc * 1e5) if sc is not None else None,
            "package_agreement_rs": round(ag * 1e5) if ag is not None else None,
            "contractor": None, "contractor_raw": None, "status": "official", "source": SRC})
        n += 1
    cov[sid] = n
for i, r in enumerate(rows):
    if r["awarded"] and re.match(r"\d{2}-\d{2}-\d{4}$", r["awarded"]):
        d, m, y = r["awarded"].split("-"); r["awarded"] = f"{y}-{m}-{d}"
meta = {"source": SRC, "report": "/PMGSYCitizen/Tend_Agr_DetailsReport, all states, all years, all schemes, Total 'Work Awarded' drill-through, CSV export",
        "as_of": "2026-12-12", "n": len(rows), "units": "value_rs = sanctioned cost of the work (Rs, from Rs lakh); package_agreement_rs = agreement amount of the whole package (repeated on each work in it)",
        "awarded": "date column the report labels SANCTION_YEAR; for works with an agreement it holds the agreement/award date (blank for older works)",
        "contractor": "null: OMMAS public citizen reports do not show the contractor on works lists; the Contractor Information report did not render for anonymous requests (2026-12-12)",
        "rows_by_pmgsy_state_id": cov}
DASH = str.maketrans({"\u2013": "-", "\u2014": "-"})
for r in rows:
    for kk in ("title", "block", "dt_name"):
        if r[kk]: r[kk] = r[kk].translate(DASH)
json.dump({"meta": meta, "rows": rows}, open(H + "/contracts_pmgsy.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(rows), cov)
