import json, os, re, sys, difflib, collections
sys.path.insert(0, os.path.dirname(__file__))
import pandas as pd
from common import LGD, NAME, st_abbr, norm_contractor, scrub
H = os.path.dirname(os.path.abspath(__file__)) + "/../money"
RAW = H + "/raw/mplads"
SRC = "https://mplads.mospi.gov.in/digigov/dashboard.html"
API = "https://mplads.mospi.gov.in/rest/PreLoginDashboardData/getTilesReportData"
AS_OF = "2026-12-12"
def load(tag, i):
    fn = f"{RAW}/rep_{tag}_{i}.json"
    if not os.path.exists(fn) or os.path.getsize(fn) < 10: return None
    d = json.loads(open(fn, "rb").read().decode("utf-8", "replace"))
    v = list(d.values())[0]; rows = json.loads(v) if isinstance(v, str) else v
    return [r for r in rows if r.get("MP_NAME")]
def k(r): return (re.sub(r"\s+", " ", r["MP_NAME"].strip().upper()), (r.get("CONSTITUENCY") or "").strip().upper(), (r.get("STATE_NAME") or "").strip().upper())
MPS = json.load(open(H + "/../elected/mps.json"))
def cn(s): return re.sub(r"[^A-Z]", "", re.sub(r"_[A-Z]{2}$", "", s.upper()).replace("&", "AND").replace("(SC)", "").replace("(ST)", "").replace("ISLANDS", ""))
PCS = collections.defaultdict(dict)
for m in MPS:
    ab = m["pc_id"].split("-")[0]; PCS[ab][cn(m["pc"])] = (m["pc_id"], m["pc"], m["name"])
ALIAS = {"BARAMULLAH": "BARAMULLA", "NOWGONG": "NAGAON", "NARASAPURAM": "NARSAPURAM", "DAMANANDDIU": "DAMANANDDIU", "DADRAANDNAGARHAVELI": "DADRAANDNAGARHAVELI"}
def pc_lookup(st, const, mp):
    if not st: return None, None, "no state"
    if st == "DN": st = "DD"
    c = cn(const); c = ALIAS.get(c, c); cand = PCS.get(st, {})
    if c in cand: return cand[c][0], cand[c][1], "exact"
    m = difflib.get_close_matches(c, list(cand), n=1, cutoff=0.75)
    if m: return cand[m[0]][0], cand[m[0]][1], "fuzzy"
    nm = [v for v in cand.values() if difflib.SequenceMatcher(None, (v[2] or "").upper(), mp.upper()).ratio() > 0.85]
    if len(nm) == 1: return nm[0][0], nm[0][1], "by_mp_name"
    return None, None, "unmatched"
out, vendors, unmatched = [], [], []
for tag, house in [("ls18", "LS"), ("rs_sitting", "RS")]:
    alloc = load(tag, 0)
    if not alloc: continue
    exp, rec, comp, sanc = (load(tag, i) or [] for i in (1, 2, 3, 4))
    agg = collections.defaultdict(lambda: collections.Counter())
    for r in exp: agg[k(r)]["spent"] += r.get("FUND_DISBURSED_AMT") or 0; agg[k(r)]["n_pay"] += 1
    for r in rec: agg[k(r)]["rec_amt"] += r.get("RECOMMENDED_AMOUNT") or 0; agg[k(r)]["rec_n"] += 1
    for r in comp: agg[k(r)]["comp_amt"] += r.get("ACTUAL_AMOUNT") or 0; agg[k(r)]["comp_n"] += 1
    for r in sanc: agg[k(r)]["sanc_amt"] += r.get("SANCTION_AMOUNT") or r.get("SANCTIONED_AMOUNT") or 0; agg[k(r)]["sanc_n"] += 1
    for r in sorted(alloc, key=lambda r: (r.get("STATE_NAME") or "", r.get("CONSTITUENCY") or "")):
        key = k(r); a = agg.get(key, collections.Counter()); st = st_abbr(r.get("STATE_NAME"))
        rec_ = {"house": house, "pc_id": None, "pc": None, "st": LGD.get(st) if st else None, "st_name": NAME.get(st) if st else r.get("STATE_NAME"),
                "name": r["MP_NAME"].strip(), "constituency_raw": r.get("CONSTITUENCY"), "tenure": r.get("TENURE"),
                "term_start": r.get("TENURE_START_DATE"), "term_end": r.get("TENURE_END_DATE"),
                "allocated": round(r.get("ALLOCATED_AMT") or 0, 2),
                "sanctioned": round(a["sanc_amt"], 2) if sanc else None, "works_sanctioned": a["sanc_n"] if sanc else None,
                "spent": round(a["spent"], 2), "vendor_payments": a["n_pay"],
                "works_recommended": a["rec_n"], "recommended_amt": round(a["rec_amt"], 2),
                "works_completed": a["comp_n"], "completed_amt": round(a["comp_amt"], 2),
                "status": "official", "source": SRC, "api": API, "as_of": AS_OF}
        if house == "LS":
            no, nm, how = pc_lookup(st, (r.get("CONSTITUENCY") or "").upper(), r["MP_NAME"])
            if no: rec_["pc_id"] = no; rec_["pc"] = nm; rec_["pc_match"] = how
            else: unmatched.append([st, r.get("CONSTITUENCY"), r["MP_NAME"]])
        out.append(rec_)
    for r in exp:
        st = st_abbr(r.get("STATE_NAME")); raw = scrub(r.get("VENDOR_NAME"))
        vendors.append({"house": house, "st": LGD.get(st) if st else None, "st_name": NAME.get(st) if st else r.get("STATE_NAME"),
            "mp": r["MP_NAME"].strip(), "constituency_raw": r.get("CONSTITUENCY"), "dept": r.get("IDA_NAME"), "ia": r.get("IA_NAME"),
            "title": scrub(r.get("ACTIVITY_NAME")), "work_id": r.get("WORK_ID"), "work_dtl_id": r.get("WORK_RECOMMENDATION_DTL_ID"),
            "value_rs": r.get("FUND_DISBURSED_AMT"), "contractor": norm_contractor(raw), "contractor_raw": raw, "contractor_id": r.get("VENDOR_ID"),
            "awarded": None, "paid_on": r.get("EXPENDITURE_DATE"), "work_status": r.get("WORK_STATUS"), "status": "official", "source": SRC})
# LS seats with no row on eSAKSHI: record as not published
have = {o["pc_id"] for o in out if o["house"] == "LS"}
for m in MPS:
    if m["pc_id"] not in have:
        out.append({"house": "LS", "pc_id": m["pc_id"], "pc": m["pc"], "st": m["st"], "st_name": m["st_name"], "name": m.get("name"), "allocated": None, "sanctioned": None,
                    "spent": None, "works_recommended": None, "works_completed": None, "status": "np" if m.get("status") != "vacant" else "vacant",
                    "note": "no row for this constituency in the eSAKSHI 18th Lok Sabha allocation report", "source": SRC, "as_of": AS_OF})
# attach pc_id to vendor rows
pcmap = {((o["name"] or "").upper(), (o.get("constituency_raw") or "").upper()): o["pc_id"] for o in out}
for v in vendors: v["pc_id"] = pcmap.get((v["mp"].upper(), (v["constituency_raw"] or "").upper()))
json.dump(out, open(H + "/mplads.json", "w"), ensure_ascii=False, separators=(",", ":"))
json.dump(vendors, open(H + "/contracts_mplads.json", "w"), ensure_ascii=False, separators=(",", ":"))
c = collections.Counter(o["house"] for o in out)
print("mps", c, "unmatched", len(unmatched), unmatched[:30], "vendor rows", len(vendors), "distinct vendors", len({v['contractor_id'] for v in vendors}))
for h in ("LS", "RS"):
    s = [o for o in out if o["house"] == h]
    if s: print(h, "alloc cr", round(sum(o["allocated"] or 0 for o in s)/1e7, 2), "spent cr", round(sum(o["spent"] or 0 for o in s)/1e7, 2), "rec", sum(o["works_recommended"] or 0 for o in s), "comp", sum(o["works_completed"] or 0 for o in s), "sanc", sum((o.get("works_sanctioned") or 0) for o in s))
