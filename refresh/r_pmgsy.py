"""PMGSY physical and financial progress by district (data.gov.in OGD, updated daily by MoRD / OMMAS).

Rewrites the "pm" arrays and meta.pmgsy of in/delivery.json:
pm = [road works sanctioned, road works completed, length sanctioned km, length completed km,
      cost of works sanctioned, expenditure] (km and money rounded to whole numbers, as built).
Needs DATA_GOV_IN_KEY (data.gov.in API key); skipped if it is not set.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import lgd

DATASET = "pmgsy_progress"
FRESH_NAME = "PMGSY rural roads progress by district (data.gov.in, daily)"
RESOURCE = "d4361151-6d41-43c7-98cd-9a6cd90b5ca4"
SOURCE = "https://www.data.gov.in/resource/physical-financial-progress-pradhan-mantri-gram-sadak-yojna-pmgsy-date"
HOST = "api.data.gov.in"
TIME_CAP = 8 * 60
MANIFEST = ["in/delivery.json"]
MIN_RATIO = 0.9
F = ["NO_OF_ROAD_WORK_SANCTIONED", "NO_OF_ROAD_WORKS_COMPLETED", "LENGTH_OF_ROAD_WORK_SANCTIONED_KM", "LENGTH_OF_ROAD_WORK_COMPLETED_KM",
     "COST_OF_WORKS_SANCTIONED_LAKHS", "EXPENDITURE_OCCURED_LAKHS"]


def pm_rows(recs):
    m = lgd.Matcher()
    g, un = lgd.group(recs, "STATE_NAME", "DISTRICT_NAME", m)
    rows = {}
    for k, v in g.items():
        t = [round(sum(lgd.num(r[f]) or 0 for r in v["recs"]), 3) for f in F]
        rows[str(k)] = [t[0], t[1], round(t[2]), round(t[3]), round(t[4]), round(t[5])]
    return rows, un


def merge(old, part, rows, meta_part):
    """Replace one part ('pm' or 'jj') across districts; keep other parts and the old key order."""
    d = {}
    for k, e in old["d"].items():
        e2 = dict(e)
        if k in rows:
            e2[part] = rows[k]
        else:
            e2.pop(part, None)
        if e2:
            d[k] = {p: e2[p] for p in ("pm", "jj", "sb") if p in e2}
    for k in sorted((k for k in rows if k not in d), key=int):
        d[k] = {part: rows[k]}
    meta = dict(old["meta"])
    meta[meta_part[0]] = meta_part[1]
    return {"meta": meta, "d": d}


def refresh(stage, recs=None, meta=None):
    key = C.data_gov_key()
    if recs is None:
        if not key:
            raise C.Skip("DATA_GOV_IN_KEY not set")
        meta, recs = lgd.ogd_records(RESOURCE, key)
    old, _, ea = C.read_shard("in/delivery.json")
    rows, un = pm_rows(recs)
    as_of = (meta.get("updated_date") or "")[:10] or C.today()
    new = merge(old, "pm", rows, ("pmgsy", {"as_of": as_of, "src": SOURCE}))
    stage.write("in/delivery.json", new, ea)
    old_n = sum(1 for e in old["d"].values() if "pm" in e)
    changed = any(old["d"].get(k, {}).get("pm") != v for k, v in rows.items()) or old_n != len(rows)
    return {"old_as_of": old["meta"].get("pmgsy", {}).get("as_of"), "new_as_of": as_of, "changed": changed,
            "counts": {"districts_old": old_n, "districts_new": len(rows), "source_rows": len(recs), "unmatched_source_districts": len(un)},
            "count_check": [old_n, len(rows), MIN_RATIO],
            "fresh": {"used_as_of": f"{as_of} (data.gov.in resource updated {meta.get('updated_date', '')})",
                      "latest_as_of": f"{as_of} (data.gov.in resource updated {meta.get('updated_date', '')})",
                      "path": "in/delivery.json (pm)"}}
