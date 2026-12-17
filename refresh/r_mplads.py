"""MPLADS eSAKSHI: every sitting MP's fund allocation, works and vendor payments.

Source: the public eSAKSHI dashboard (https://mplads.mospi.gov.in/digigov/dashboard.html).
The dashboard itself POSTs these JSON requests to
https://mplads.mospi.gov.in/rest/PreLoginDashboardData/getTilesReportData; no login,
no captcha. Same request bodies as the original build (national/money_scripts/mplads_fetch.py),
same aggregation as build_mplads.py, same shard writer as the original MP shard step.

Rewrites: in/mp/<id>.json (one per MP), in/mp/index.json, and the "mpl" and "vend"
fields of in/india.json.
"""
import collections
import difflib
import gc
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

DATASET = "mplads"
FRESH_NAME = "MPLADS eSAKSHI, all sitting MPs (Lok Sabha and Rajya Sabha)"
SOURCE = "https://mplads.mospi.gov.in/digigov/dashboard.html"
API = "https://mplads.mospi.gov.in/rest/PreLoginDashboardData/getTilesReportData"
HOST = "mplads.mospi.gov.in"
TIME_CAP = 40 * 60  # about 330 MB of JSON across 10 requests; the 2026-12-12 build took 27 min
MANIFEST = ["in/mp/*.json", "in/mp/index.json", "in/india.json"]
MIN_RATIO = 0.95  # MP count is stable (543 LS + about 225 RS); a bigger drop means a broken report

KEYS = ["Allocated Limit for Hon'ble MPs", "Expenditure on Completed and On-going Works as on Date",
        "Works Recommended", "Works Completed", "Works Sanctioned"]
COMBOS = [("0,0,0,2,7", "ls18", "LS"), ("0,0,0,1,1", "rs_sitting", "RS")]

# ---- helpers copied from national/money_scripts/common.py ----
LGD = {"JK": 1, "HP": 2, "PB": 3, "CH": 4, "UK": 5, "HR": 6, "DL": 7, "RJ": 8, "UP": 9, "BR": 10, "SK": 11, "AR": 12, "NL": 13, "MN": 14, "MZ": 15, "TR": 16, "ML": 17, "AS": 18, "WB": 19, "JH": 20, "OD": 21, "CG": 22, "MP": 23, "GJ": 24, "DN": 38, "DD": 38, "MH": 27, "AP": 28, "KA": 29, "GA": 30, "LD": 31, "KL": 32, "TN": 33, "PY": 34, "AN": 35, "TS": 36, "LA": 37}
NAME = {"JK": "Jammu and Kashmir", "HP": "Himachal Pradesh", "PB": "Punjab", "CH": "Chandigarh", "UK": "Uttarakhand", "HR": "Haryana", "DL": "Delhi", "RJ": "Rajasthan", "UP": "Uttar Pradesh", "BR": "Bihar", "SK": "Sikkim", "AR": "Arunachal Pradesh", "NL": "Nagaland", "MN": "Manipur", "MZ": "Mizoram", "TR": "Tripura", "ML": "Meghalaya", "AS": "Assam", "WB": "West Bengal", "JH": "Jharkhand", "OD": "Odisha", "CG": "Chhattisgarh", "MP": "Madhya Pradesh", "GJ": "Gujarat", "DN": "Dadra and Nagar Haveli and Daman and Diu", "DD": "Dadra and Nagar Haveli and Daman and Diu", "MH": "Maharashtra", "AP": "Andhra Pradesh", "KA": "Karnataka", "GA": "Goa", "LD": "Lakshadweep", "KL": "Kerala", "TN": "Tamil Nadu", "PY": "Puducherry", "AN": "Andaman and Nicobar Islands", "TS": "Telangana", "LA": "Ladakh"}


def _k(s):
    return re.sub(r"[^a-z]", "", s.lower().replace("&", "and"))


BYNAME = {_k(v): k for k, v in NAME.items()}
BYNAME.update({_k("Orissa"): "OD", _k("Uttaranchal"): "UK", _k("Pondicherry"): "PY", _k("NCT of Delhi"): "DL", _k("Andaman And Nicobar"): "AN",
               _k("Dadra And Nagar Haveli"): "DN", _k("Daman And Diu"): "DD", _k("Daman & Diu"): "DD", _k("Dadra & Nagar Haveli"): "DN", _k("Chattisgarh"): "CG",
               _k("The Dadra And Nagar Haveli And Daman And Diu"): "DN", _k("Jammu & Kashmir"): "JK"})


def st_abbr(name):
    return BYNAME.get(_k(name or ""))


EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
# vendor "names" that are really a bank account, IFSC code, PAN or GSTIN
PAYEE_TOK = re.compile(r"(?<![A-Za-z0-9])(?:\d{9,18}|[A-Za-z]{3}[PCHFATBLJGpchfatbljg][A-Za-z]\d{4}[A-Za-z]|\d{2}[A-Za-z]{5}\d{4}[A-Za-z0-9]{4}|[A-Za-z]{4}0[A-Za-z0-9]{6})(?![A-Za-z0-9])")
PAYEE_ONLY = re.compile(r"^[A-Za-z]{2,8}\d{6,}$")
NOT_GIVEN = "Payee name not given (account or tax number in the record)"


def unid(name):
    """Drop bank account, IFSC, PAN and GSTIN tokens from a payee name; if nothing readable is left, say so."""
    t = name.strip()
    if PAYEE_ONLY.match(t):
        return NOT_GIVEN
    if not PAYEE_TOK.search(t):
        return name
    y = PAYEE_TOK.sub(" ", t)
    y = re.sub(r"(?i)\b(?:a/?c(?:\s*no)?|account(?:\s*no)?|ifsc(?:\s*code)?|pan|gstin?)\b[\s.:#-]*", " ", y)
    y = re.sub(r"\s+", " ", y).strip(" ,;:-/.()")
    return y if re.search(r"[A-Za-z]{3}", y) else NOT_GIVEN
PHONE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")


def scrub(s):
    """Remove any email address or Indian mobile number that appears inside a source string."""
    if s is None:
        return None
    s = EMAIL.sub("", str(s))
    s = PHONE.sub("", s)
    return re.sub(r"\s+", " ", s).strip(" ,;-")


SUFFIX = [(r"\bPVT\.?\b|\bPRIVATE\b", "PVT"), (r"\bLTD\.?\b|\bLIMITED\b", "LTD"), (r"\bM/S\.?\s*|\bMESSRS\.?\s*", ""), (r"\bCO\.\b", "CO"),
          (r"\bCORPN\.?\b|\bCORP\.?\b", "CORPORATION"), (r"\b(ENGG|ENGRS)\.?\b", "ENGINEERS"), (r"\bCONST\.?\b|\bCONSTN\.?\b|\bCONSTRUCTIONS\b", "CONSTRUCTION"),
          (r"\b&\b|\bAND\b", "AND"), (r"\bSHRI\b|\bSRI\b|\bSMT\.?\b", "")]


def norm_contractor(raw):
    if not raw:
        return None
    if raw.startswith("Payee name not given"):
        return raw
    s = scrub(raw).upper().replace("&", " AND ")
    for p, r in SUFFIX:
        s = re.sub(p, r, s)
    s = re.sub(r"[^A-Z0-9 ]", " ", s)
    s = re.sub(r"\bPVT\s+LTD\b", "PVT LTD", s)
    return re.sub(r"\s+", " ", s).strip() or None


# ---- fetching ----
def parse_report(raw_bytes):
    d = json.loads(raw_bytes.decode("utf-8", "replace"))
    v = list(d.values())[0]
    rows = json.loads(v) if isinstance(v, str) else v
    return [r for r in rows if r.get("MP_NAME")]


def get_rows_live(combo, tag, i):
    body = json.dumps({"combo": combo, "key": KEYS[i]}).encode()
    raw = C.fetch(API, data=body, timeout=600, retries=3,
                  headers={"Content-Type": "application/json; charset=utf-8", "Referer": SOURCE})
    rows = parse_report(raw)
    del raw
    return rows


def get_rows_local(combo, tag, i):
    """Developer check only: MPLADS_RAW_DIR holds rep_<tag>_<i>.json files from an earlier fetch."""
    fn = os.path.join(os.environ["MPLADS_RAW_DIR"], f"rep_{tag}_{i}.json")
    if not os.path.exists(fn) or os.path.getsize(fn) < 10:
        return None
    return parse_report(open(fn, "rb").read())


# ---- build (port of build_mplads.py) ----
def k(r):
    return (re.sub(r"\s+", " ", r["MP_NAME"].strip().upper()), (r.get("CONSTITUENCY") or "").strip().upper(), (r.get("STATE_NAME") or "").strip().upper())


def cn(s):
    return re.sub(r"[^A-Z]", "", re.sub(r"_[A-Z]{2}$", "", s.upper()).replace("&", "AND").replace("(SC)", "").replace("(ST)", "").replace("ISLANDS", ""))


ALIAS = {"BARAMULLAH": "BARAMULLA", "NOWGONG": "NAGAON", "NARASAPURAM": "NARSAPURAM"}


def build_records(get_rows, as_of):
    L = C.lookup("ls_seats.json")
    MPS = [dict(zip(L["fields"], r)) for r in L["rows"]]
    PCS = collections.defaultdict(dict)
    for m in MPS:
        PCS[m["pc_id"].split("-")[0]][cn(m["pc"])] = (m["pc_id"], m["pc"], m["name"])

    def pc_lookup(st, const, mp):
        if not st:
            return None, None, "no state"
        if st == "DN":
            st = "DD"
        c = cn(const)
        c = ALIAS.get(c, c)
        cand = PCS.get(st, {})
        if c in cand:
            return cand[c][0], cand[c][1], "exact"
        mm = difflib.get_close_matches(c, list(cand), n=1, cutoff=0.75)
        if mm:
            return cand[mm[0]][0], cand[mm[0]][1], "fuzzy"
        nm = [v for v in cand.values() if difflib.SequenceMatcher(None, (v[2] or "").upper(), mp.upper()).ratio() > 0.85]
        if len(nm) == 1:
            return nm[0][0], nm[0][1], "by_mp_name"
        return None, None, "unmatched"

    out, vendors, unmatched = [], [], []
    for combo, tag, house in COMBOS:
        alloc = get_rows(combo, tag, 0)
        if not alloc:
            raise C.Unreachable(f"empty allocation report for {tag}")
        agg = collections.defaultdict(collections.Counter)
        exp = None
        for i in (1, 2, 3, 4):
            rows = get_rows(combo, tag, i)
            if rows is None:
                raise C.Unreachable(f"missing report {tag} {i}")
            if i == 1:
                exp = rows
                for r in rows:
                    agg[k(r)]["spent"] += r.get("FUND_DISBURSED_AMT") or 0
                    agg[k(r)]["n_pay"] += 1
            else:
                for r in rows:
                    if i == 2:
                        agg[k(r)]["rec_amt"] += r.get("RECOMMENDED_AMOUNT") or 0; agg[k(r)]["rec_n"] += 1
                    elif i == 3:
                        agg[k(r)]["comp_amt"] += r.get("ACTUAL_AMOUNT") or 0; agg[k(r)]["comp_n"] += 1
                    else:
                        agg[k(r)]["sanc_amt"] += r.get("SANCTION_AMOUNT") or r.get("SANCTIONED_AMOUNT") or 0; agg[k(r)]["sanc_n"] += 1
                del rows
                gc.collect()
        if not exp:
            raise C.Unreachable(f"empty expenditure report for {tag}")
        for r in sorted(alloc, key=lambda r: (r.get("STATE_NAME") or "", r.get("CONSTITUENCY") or "")):
            key = k(r)
            a = agg.get(key, collections.Counter())
            st = st_abbr(r.get("STATE_NAME"))
            rec = {"house": house, "pc_id": None, "pc": None, "st": LGD.get(st) if st else None, "st_name": NAME.get(st) if st else r.get("STATE_NAME"),
                   "name": r["MP_NAME"].strip(), "constituency_raw": r.get("CONSTITUENCY"),
                   "allocated": round(r.get("ALLOCATED_AMT") or 0, 2),
                   "sanctioned": round(a["sanc_amt"], 2), "works_sanctioned": a["sanc_n"],
                   "spent": round(a["spent"], 2), "works_recommended": a["rec_n"], "works_completed": a["comp_n"],
                   "status": "official"}
            if house == "LS":
                no, nm, how = pc_lookup(st, (r.get("CONSTITUENCY") or "").upper(), r["MP_NAME"])
                if no:
                    rec["pc_id"] = no; rec["pc"] = nm
                else:
                    unmatched.append([st, r.get("CONSTITUENCY"), r["MP_NAME"]])
            out.append(rec)
        for r in exp:
            st = st_abbr(r.get("STATE_NAME"))
            raw = scrub(r.get("VENDOR_NAME"))
            if raw:
                raw = unid(raw)
            vendors.append({"house": house, "mp": r["MP_NAME"].strip(), "constituency_raw": r.get("CONSTITUENCY"), "dept": r.get("IDA_NAME"),
                            "title": scrub(r.get("ACTIVITY_NAME")), "work_id": r.get("WORK_ID"), "value_rs": r.get("FUND_DISBURSED_AMT"),
                            "contractor": norm_contractor(raw), "contractor_id": r.get("VENDOR_ID"),
                            "paid_on": r.get("EXPENDITURE_DATE"), "work_status": r.get("WORK_STATUS")})
        del exp, alloc, agg
        gc.collect()
    have = {o["pc_id"] for o in out if o["house"] == "LS"}
    for m in MPS:
        if m["pc_id"] not in have:
            out.append({"house": "LS", "pc_id": m["pc_id"], "pc": m["pc"], "st": m["st"], "st_name": m["st_name"], "name": m.get("name"),
                        "allocated": None, "sanctioned": None, "spent": None, "works_recommended": None, "works_completed": None,
                        "status": "np" if m.get("status") != "vacant" else "vacant"})
    return out, vendors, unmatched


def shard_id(o):
    if o["house"] == "LS":
        return o["pc_id"]
    return "RS-" + re.sub(r"[^A-Z]", "", o["name"].upper())[:24]


def build_shards(out, vendors, as_of):
    src = f"MPLADS eSAKSHI public dashboard (mplads.mospi.gov.in), {as_of}"
    byk = collections.defaultdict(list)
    for x in vendors:
        byk[(x["house"], x["mp"].upper(), (x["constituency_raw"] or "").upper())].append(x)
    files = {}
    for o in out:
        i = shard_id(o)
        if not i:
            continue
        rows = byk.get((o["house"], (o["name"] or "").upper(), (o.get("constituency_raw") or "").upper()), [])
        v = collections.defaultdict(lambda: [0, 0])
        ag = collections.defaultdict(float)
        w = {}
        for x in rows:
            kk = (x["contractor_id"], x["contractor"])
            v[kk][0] += x["value_rs"] or 0; v[kk][1] += 1
            ag[x["dept"]] += x["value_rs"] or 0
            w.setdefault(x["work_id"], []).append(x)
        vend = [[kk[1], round(a), b] for kk, (a, b) in sorted(v.items(), key=lambda t: -t[1][0])]
        ags = [[kk, round(a)] for kk, a in sorted(ag.items(), key=lambda t: -t[1])]
        works = []
        for wid, xs in w.items():
            works.append([wid, xs[0]["title"], round(sum(x["value_rs"] or 0 for x in xs)), xs[0]["work_status"], xs[0]["paid_on"],
                          sorted({x["contractor"] for x in xs})[:3]])
        works.sort(key=lambda t: -t[2])
        rec = {"pc_id": o["pc_id"], "house": o["house"], "name": o["name"], "pc": o["pc"], "st": o["st"], "st_name": o["st_name"],
               "allocated": o["allocated"], "sanctioned": o["sanctioned"], "spent": o["spent"], "works_recommended": o["works_recommended"],
               "works_sanctioned": o.get("works_sanctioned"), "works_completed": o["works_completed"],
               "vendors": vend[:40], "n_vendors": len(vend), "n_payments": len(rows), "agencies": ags[:8], "works": works[:60],
               "source": src, "status": o["status"]}
        rec["flag"] = o["flag"] = mp_flag(o["name"], o.get("works_sanctioned"), len(rows), as_of)
        prev = files.get(i)
        # a seat listed twice (by-election: outgoing and incoming MP) keeps the record with money attached
        if prev is None or (rec["allocated"] or 0) >= (prev["allocated"] or 0):
            files[i] = rec
    index = {}
    for o in out:
        i = shard_id(o)
        if not i:
            continue
        ab = o["pc_id"].split("-")[0] if o["house"] == "LS" else st_abbr(o["st_name"])
        if ab == "DD":
            ab = "DN"
        index.setdefault(ab, []).append([i, o["house"], o["name"], o["pc"] if o["house"] == "LS" else "Rajya Sabha",
                                         o["allocated"] or 0, o["spent"] or 0, o["works_completed"] or 0, files[i]["n_vendors"], files[i].get("flag")])
    return files, index


def mp_flag(name, works_sanctioned, n_payments, as_of):
    """'early': term began within about the last year (Rajya Sabha names carry the term, e.g. '(2026-32)').
    'nomatch': works are sanctioned but no payment could be matched to this MP, usually a spelling
    difference between eSAKSHI reports; showing 0% paid out would be wrong."""
    y = int(as_of[:4]); m = int(as_of[5:7])
    t = re.search(r"\((\d{4})-\d{2,4}\)", name or "")
    if t and int(t.group(1)) >= (y if m > 6 else y - 1):
        return "early"
    if (works_sanctioned or 0) > 0 and not n_payments:
        return "nomatch"
    return None


def india_fields(india, out, index):
    for s in india["states"]:
        ls = [o for o in out if o["house"] == "LS" and o["st"] == s["st"] and not o.get("flag")]
        a = sum(o["allocated"] or 0 for o in ls)
        sp = sum(o["spent"] or 0 for o in ls)
        s["mpl"] = round(100 * sp / a, 1) if a else None
        s["vend"] = sum(r[7] for r in index.get(s["ab"], []))
    return india


def guard(old_idx, index):
    """MP fund payments only ever add up over a term. Refuse to publish a week where they fall sharply,
    which means a report came back empty, truncated or with renamed fields."""
    rows = lambda ix: [r for v in ix.values() for r in v]
    spent = lambda ix: sum(r[5] or 0 for r in rows(ix))
    vend = lambda ix: sum(r[7] or 0 for r in rows(ix))
    o_sp, n_sp, o_v, n_v = spent(old_idx), spent(index), vend(old_idx), vend(index)
    if o_sp and n_sp < 0.9 * o_sp:
        raise ValueError(f"total paid out fell from {o_sp:,.0f} to {n_sp:,.0f}; not publishing")
    if o_v and n_v < 0.9 * o_v:
        raise ValueError(f"named vendors fell from {o_v} to {n_v}; not publishing")
    was = {r[0]: r[5] or 0 for r in rows(old_idx)}
    zeroed = [r[0] for r in rows(index) if was.get(r[0], 0) > 0 and not (r[5] or 0)]
    if len(zeroed) > 5:
        raise ValueError(f"{len(zeroed)} MPs went from paid to zero ({', '.join(zeroed[:5])}...); not publishing")


def refresh(stage, get_rows=None, as_of=None):
    as_of = as_of or C.today()
    D = C.data_dir()
    old_idx, _, ea_idx = C.read_shard("in/mp/index.json")
    old_n = sum(len(v) for v in old_idx.values())
    m = re.search(r"(\d{4}-\d{2}-\d{2})", json.load(open(os.path.join(D, "in/mp/AP-1.json"))).get("source", "")) if os.path.exists(os.path.join(D, "in/mp/AP-1.json")) else None
    old_as_of = m.group(1) if m else None
    out, vendors, unmatched = build_records(get_rows or get_rows_live, as_of)
    files, index = build_shards(out, vendors, as_of)
    guard(old_idx, index)
    new_n = sum(len(v) for v in index.values())
    changed = 0
    for i, rec in files.items():
        rel = f"in/mp/{i}.json"
        p = os.path.join(D, rel)
        if os.path.exists(p):
            old = json.load(open(p, encoding="utf-8"))
            o2 = dict(old); r2 = dict(rec); o2.pop("source", None); r2.pop("source", None)
            if o2 != r2:
                changed += 1
        else:
            changed += 1
        stage.write(rel, rec)
    stage.write("in/mp/index.json", C.ordered_like(old_idx, index), ea_idx)
    india, _, ea_in = C.read_shard("in/india.json")
    # national headline for the home page tiles, so they never go stale between refreshes
    ls = [o for o in out if o["house"] == "LS" and not o.get("flag")]
    a = sum(o["allocated"] or 0 for o in ls)
    india.setdefault("meta", {})["mp"] = {"pct": round(100 * sum(o["spent"] or 0 for o in ls) / a, 1) if a else None,
                                          "payments": sum(r.get("n_payments") or 0 for r in files.values()), "as_of": as_of}
    stage.write("in/india.json", india_fields(india, out, index), ea_in)
    return {"old_as_of": old_as_of, "new_as_of": as_of, "changed": changed > 0,
            "counts": {"mps_old": old_n, "mps_new": new_n, "shards_written": len(files), "shards_changed": changed,
                       "vendor_payments": len(vendors), "unmatched_ls_rows": len(unmatched)},
            "count_check": [old_n, new_n, MIN_RATIO],
            "fresh": {"used_as_of": f"{as_of} (live dashboard, all reports re-read)", "latest_as_of": f"{as_of} (live dashboard)",
                      "path": "in/mp/*.json, in/mp/index.json, in/india.json (mpl, vend)"}}
