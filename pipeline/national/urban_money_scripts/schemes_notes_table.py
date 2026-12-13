"""Print per-state coverage table (markdown) from schemes_ulb_*.json."""
import json, glob, os
NAT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []; T = [0] * 8
for f in sorted(glob.glob(os.path.join(NAT, "urban_money/schemes_ulb_*.json"))):
    d = json.load(open(f)); U = d["ulbs"].values()
    v = [len(d["ulbs"]),
         sum(1 for u in U if "amrut_2_0" in u.get("amrut", {})),
         sum(1 for u in U if u.get("amrut", {}).get("amrut_2_0", {}).get("projects") is not None),
         sum(1 for u in U if "amrut_1_0" in u.get("amrut", {})),
         sum(1 for u in U if "odf_status" in u.get("sbm_u", {})),
         sum(1 for u in U if "garbage_free_star" in u.get("sbm_u", {})),
         sum(1 for u in U if "pmay_u" in u),
         len(d["unmatched"])]
    T = [a + b for a, b in zip(T, v)]
    rows.append("| " + d["meta"]["st"] + " | " + " | ".join(map(str, v)) + " |")
print("| ST | ULBs | AMRUT 2.0 city totals | AMRUT 2.0 project lists | AMRUT 1.0 | SBM ODF cert | SBM GFC star | PMAY-U | unmatched rows |")
print("|---|---|---|---|---|---|---|---|---|")
print("\n".join(rows)); print("| **All** | " + " | ".join(map(str, T)) + " |")
