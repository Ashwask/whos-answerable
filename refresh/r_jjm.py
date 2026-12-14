"""Jal Jeevan Mission: households with a tap connection, by district (data.gov.in OGD, habitation level, daily).

Rewrites the "jj" arrays and meta.jjm of in/delivery.json:
jj = [households, households with tap connection, tap %, habitations with a contamination flag, habitations].
Source rows are one per habitation (about 1.7 million). Read as CSV pages of 10,000 sorted by
habitation_id; the API refuses offsets of 1,000,000 or more, so the first million are read ascending
and the rest descending, then de-duplicated on habitation_id (same method as the original build).
Needs DATA_GOV_IN_KEY; skipped if it is not set.
"""
import csv
import io
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import lgd
from r_pmgsy import merge

DATASET = "jjm_tap"
FRESH_NAME = "Jal Jeevan Mission tap connections by district (data.gov.in, daily)"
RESOURCE = "a7d77b40-59c7-4157-b29b-e114f7ec6c01"
SOURCE = "https://www.data.gov.in/catalog/jal-jeevan-mission-jjm"
HOST = "api.data.gov.in"
TIME_CAP = 30 * 60  # about 170 pages of 10,000 rows, roughly 3 s each plus the polite gap
MANIFEST = ["in/delivery.json"]
MIN_RATIO = 0.95
PAGE = 10000
OFFSET_LIMIT = 1000000


def page(key, off, order):
    q = urllib.parse.urlencode({"api-key": key, "format": "csv", "limit": PAGE, "offset": off, "sort[habitation_id]": order})
    b = C.fetch("https://api.data.gov.in/resource/" + RESOURCE + "?" + q, timeout=180)
    if b[:1] == b"{" or b"rate limit" in b[:300].lower():
        raise C.Unreachable("data.gov.in returned a non-CSV page")
    return b.decode("utf-8", "replace")


def add_csv(text, H):
    for r in csv.DictReader(io.StringIO(text)):
        hid = r.get("habitation_id")
        if not hid:
            continue
        upd = r.get("data_gov_update_date") or ""
        prev = H.get(hid)
        if prev is None or upd > prev[6]:
            c = r.get("water_quality_contamination")
            H[hid] = (r.get("state_name"), r.get("district_name"), lgd.num(r.get("households")) or 0,
                      lgd.num(r.get("house_connection_by_pws")) or 0, 1 if (c or "NA") not in ("NA", "", "0") else 0, 1, upd)


def total_rows(key):
    q = urllib.parse.urlencode({"api-key": key, "format": "json", "limit": 1, "offset": 0})
    d = C.fetch_json("https://api.data.gov.in/resource/" + RESOURCE + "?" + q, timeout=120)
    return int(d.get("total") or 0), d.get("updated_date")


def fetch_all(key):
    total, updated = total_rows(key)
    if total < 1000000:
        raise C.Unreachable(f"source reports only {total} rows")
    H = {}
    off = 0
    while off < min(total, OFFSET_LIMIT):
        add_csv(page(key, off, "asc"), H)
        off += PAGE
    rest = total - OFFSET_LIMIT
    off = 0
    while rest > 0 and off < rest + PAGE:
        add_csv(page(key, off, "desc"), H)
        off += PAGE
    return H, total, updated


def jj_rows(H):
    m = lgd.Matcher()
    agg = {}
    for st, dt, hh, tap, cont, hab, upd in H.values():
        a = agg.setdefault((st, dt), [0, 0, 0, 0, ""])
        a[0] += hh; a[1] += tap; a[2] += cont; a[3] += hab
        a[4] = max(a[4], upd)
    recs = [{"state_name": k[0], "district_name": k[1], "v": v} for k, v in agg.items()]
    g, un = lgd.group(recs, "state_name", "district_name", m)
    rows = {}
    for k, v in g.items():
        hh = sum(r["v"][0] for r in v["recs"]); tap = sum(r["v"][1] for r in v["recs"])
        rows[str(k)] = [hh, tap, round(100 * tap / hh, 2) if hh else None, sum(r["v"][2] for r in v["recs"]), sum(r["v"][3] for r in v["recs"])]
    mx = max((v[4] for v in agg.values()), default="")
    return rows, un, mx


def refresh(stage, H=None, total=None):
    if H is None:
        key = C.data_gov_key()
        if not key:
            raise C.Skip("DATA_GOV_IN_KEY not set")
        H, total, _ = fetch_all(key)
    if total and len(H) < 0.98 * total:
        raise C.Unreachable(f"only {len(H)} unique habitations of {total} rows read")
    old, _, ea = C.read_shard("in/delivery.json")
    rows, un, mx = jj_rows(H)
    new = merge(old, "jj", rows, ("jjm", {"as_of": mx, "src": SOURCE}))
    stage.write("in/delivery.json", new, ea)
    old_n = sum(1 for e in old["d"].values() if "jj" in e)
    changed = any(old["d"].get(k, {}).get("jj") != v for k, v in rows.items()) or old_n != len(rows)
    return {"old_as_of": old["meta"].get("jjm", {}).get("as_of"), "new_as_of": mx, "changed": changed,
            "counts": {"districts_old": old_n, "districts_new": len(rows), "habitations": len(H), "source_rows": total, "unmatched_source_districts": len(un)},
            "count_check": [old_n, len(rows), MIN_RATIO],
            "fresh": {"used_as_of": f"{mx} (newest habitation record)", "latest_as_of": f"{mx} (newest habitation record)", "path": "in/delivery.json (jj)"}}
