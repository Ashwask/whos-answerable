"""State + district name to LGD district code (port of fresh2_scripts/lgdmatch.py; tables in lookups/)."""
import difflib
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C


def n(s):
    s = (s or "").upper().replace("&", " AND ")
    s = re.sub(r"\b(DISTRICT|DIST)\b", "", s)
    return re.sub(r"[^A-Z0-9]", "", s)


class Matcher:
    def __init__(self):
        al = C.lookup("lgd_alias.json")
        self.st_alias = al["state_alias"]
        self.dt_alias = {n(k): n(v) for k, v in al["district_alias"].items()}
        self.by = {}
        for d, dt, st, sl in C.lookup("lgd_districts.json")["rows"]:
            if d is None:
                continue
            self.by.setdefault(n(st), {})[n(dt)] = (d, dt, st, sl)

    def st(self, name):
        k = n(name)
        k = self.st_alias.get(k, k)
        return k if k in self.by else None

    def match(self, state, dist, fuzzy=0.84):
        sk = self.st(state)
        if not sk:
            return None, "no_state"
        dk = n(dist)
        tbl = self.by[sk]
        if sk == "KARNATAKA" and dk == "BIJAPUR":
            dk = "VIJAYAPURA"
        if dk not in tbl and self.dt_alias.get(dk) in tbl:
            return tbl[self.dt_alias[dk]], "alias"
        if dk in tbl:
            return tbl[dk], "exact"
        c = difflib.get_close_matches(dk, list(tbl), 1, fuzzy)
        if c:
            return tbl[c[0]], "fuzzy"
        return None, "unmatched"


def num(x):
    if x is None:
        return None
    if isinstance(x, (int, float)):
        return x
    x = str(x).strip().replace(",", "")
    if x in ("", "NA", "-"):
        return None
    try:
        f = float(x)
        return int(f) if f.is_integer() else f
    except ValueError:
        return None


def group(recs, stf, dtf, m):
    g = {}
    un = {}
    for r in recs:
        hit, h = m.match(r[stf], r[dtf])
        if not hit:
            key = f"{r[stf]} / {r[dtf]}"
            un[key] = un.get(key, 0) + 1
            continue
        g.setdefault(hit[0], {"hit": hit, "recs": [], "src": set()})
        g[hit[0]]["recs"].append(r)
        g[hit[0]]["src"].add(r[dtf])
    return g, un


def ogd_records(resource, key, filters=None, page=1000, max_pages=200):
    """All records of a data.gov.in OGD resource (JSON). Returns (meta, records)."""
    import urllib.parse
    recs, off, d = [], 0, None
    for _ in range(max_pages):
        q = {"api-key": key, "format": "json", "limit": page, "offset": off}
        q.update(filters or {})
        d = C.fetch_json("https://api.data.gov.in/resource/" + resource + "?" + urllib.parse.urlencode(q), timeout=120)
        if "records" not in d:
            raise C.Unreachable("data.gov.in returned no records: " + str(d)[:200])
        recs += d["records"]
        off += page
        if off >= int(d.get("total", 0) or 0) or not d["records"]:
            break
    meta = {k: v for k, v in (d or {}).items() if k != "records"}
    return meta, recs
