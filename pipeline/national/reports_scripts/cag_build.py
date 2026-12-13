import re, json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
from net import get, sha256, UA
from states import ST
from cag_classify import classify
import cag_findings as CF

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
W = os.path.join(BASE, "_work")
CACHE = os.path.join(W, "findings_cache.json")
N = int(os.environ.get("NFIND", "6"))
ONLY = sys.argv[1:] or None
MAXMB = 150

L = json.load(open(os.path.join(W, "cag_list.json")))
U = json.load(open(os.path.join(W, "cag_ut.json")))
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}

UTNAME = {"AN": "Andaman", "CH": "Chandigarh", "LD": "Lakshadweep", "DN": r"Dadra|Daman", "DD": r"Dadra|Daman", "LA": "Ladakh"}

def rows_for(st):
    rows = list(L.get(st + "_49", [])) + list(L.get(st + "_51", []))
    if st == "JK":
        rows += [r for r in U.get("JK", []) if (r.get("state_label") or "").startswith("Jammu") or re.search(r"Jammu", r["title"])]
    elif st in ("DL", "PY"):
        nm = "Delhi" if st == "DL" else "Puducherry"
        rows += [r for r in U.get(st, []) if re.search(nm, r["title"])]
    elif st in UTNAME:
        key = "DN" if st == "DD" else st
        rows += [r for r in U.get(key, []) if re.search(UTNAME[st], r["title"])]
    seen, out = set(), []
    for r in rows:
        k = r.get("pdf") or r.get("details")
        if k in seen:
            continue
        seen.add(k); out.append(r)
    return out

import html as _H, urllib.parse as _UP
def fixurl(u):
    if not u:
        return u
    return _UP.quote(_H.unescape(u), safe=":/%()&-._~,+=?")

def year_of(r):
    m = re.search(r"Report\s*No\.?\s*(\d+)\s*(?:of|for)\s*(?:the\s*)?(?:year\s*)?(\d{4})", r["title"], re.I)
    rn = ("Report No. %s of %s" % (m.group(1), m.group(2))) if m else None
    y = int(m.group(2)) if m else None
    dy = int(r["date"][-4:]) if r.get("date") and r["date"][-4:].isdigit() else None
    return rn, y or dy, dy

PRIO = ["roads", "pmgsy", "water_supply", "urban_local_bodies", "panchayats", "smart_cities", "housing", "sanitation", "amrut", "metro", "local_bodies", "rural_development", "procurement", "infrastructure_general"]

def rank(r):
    s = r["sectors"]
    best = min(PRIO.index(x) for x in s) if s else 99
    return (0 if best < 10 else 1, -(r["year"] or 0), best)

def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    time.sleep(1.1)
    with urllib.request.urlopen(req, timeout=300) as resp:
        cl = int(resp.headers.get("Content-Length") or 0)
        if cl > MAXMB * 1e6:
            return "too_large_%dMB" % (cl // 1e6)
        with open(dest + ".part", "wb") as f:
            while True:
                b = resp.read(1 << 20)
                if not b:
                    break
                f.write(b)
    os.replace(dest + ".part", dest)
    return None

def build(st):
    code, name = ST[st]
    rows = rows_for(st)
    recs = []
    for r in rows:
        sec = classify(r)
        if not sec:
            continue
        rn, y, dy = year_of(r)
        if (y or 0) < 2019 and (dy or 0) < 2019:
            continue
        did = re.search(r"(\d+)$", r.get("details", "")).group(1)
        recs.append({"id": "cag-" + did, "title": r["title"], "report_no": rn, "year": y, "tabled_or_listed": r.get("date"),
                     "st": code, "st_name": name, "ST": st, "audit_type": r.get("type"), "sectors": sec,
                     "cag_sector": r.get("sector") or None, "summary": r.get("summary") or None,
                     "url": fixurl(r.get("pdf")), "details": r.get("details"), "status": "official", "tier": "Audit finding",
                     "source": r.get("details"), "as_of": "2026-12-12", "findings": []})
    recs.sort(key=rank)
    done = 0; tries = 0
    for rec in recs:
        if done >= N or tries >= N + 5 or not rec["url"]:
            continue
        key = rec["id"]
        if key not in cache:
            d = os.path.join(BASE, "docs", st); os.makedirs(d, exist_ok=True)
            dest = os.path.join(d, key + ".pdf")
            err = None
            try:
                if not os.path.exists(dest):
                    err = download(rec["url"], dest)
            except Exception as e:
                err = "download_error: %s" % str(e)[:100]
            if err:
                cache[key] = {"error": err}
            else:
                try:
                    f, meta = CF.findings(dest, "DN" if st == "DD" else st)
                    cache[key] = {"findings": f, "meta": meta, "local": "docs/%s/%s.pdf" % (st, key), "sha256": sha256(dest),
                                  "bytes": os.path.getsize(dest)}
                except Exception as e:
                    cache[key] = {"error": "extract_error: %s" % str(e)[:100], "local": "docs/%s/%s.pdf" % (st, key), "sha256": sha256(dest)}
            json.dump(cache, open(CACHE, "w"))
            print(st, key, cache[key].get("error") or (len(cache[key]["findings"]), cache[key]["meta"]), flush=True)
        c = cache[key]
        if "local" in c:
            rec["local"] = c["local"]; rec["sha256"] = c["sha256"]
        if c.get("findings") is not None and "findings" in c:
            rec["findings"] = c["findings"]; rec["findings_method"] = ("OCR of " if c["meta"].get("ocr") else "text of ") + (c["meta"].get("section") or "no summary section located")
        if c.get("error"):
            rec["findings_note"] = c["error"]
        tries += 1
        if rec["findings"]:
            done += 1
    for rec in recs:
        if "findings_method" not in rec and "findings_note" not in rec:
            rec["findings_note"] = "findings not extracted (outside per-state extraction budget); PDF at url"
    out = {"st": code, "st_name": name, "ST": st, "as_of": "2026-12-12", "source": "https://cag.gov.in/en/audit-report",
           "method": "cag.gov.in audit-report listing filtered by state and year 2019 onward, sector keyword filter; findings auto-extracted verbatim from the report's Executive Summary or Overview pages (page = PDF page number)",
           "reports": recs}
    json.dump(out, open(os.path.join(BASE, "cag_%s.json" % st), "w"), ensure_ascii=False)
    return len(recs)

if __name__ == "__main__":
  order = ONLY or ["KA", "TN", "MH", "UP", "RJ", "MP", "KL", "OD", "WB", "BR", "GJ", "AP", "TS", "PB", "HR", "HP", "UK", "JH", "CG", "AS",
                 "DL", "JK", "GA", "PY", "ML", "MN", "MZ", "NL", "SK", "TR", "AR", "LA", "AN", "CH", "LD", "DN", "DD"]
  for st in order:
    print("==", st, build(st), flush=True)
