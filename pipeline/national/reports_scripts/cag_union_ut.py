"""UTs without legislature (AN, CH, LD, DN/DD, LA) are audited in Union Government (Civil) compliance reports.
Fetch those reports (2019 on), read full text, keep paragraphs that name the UT, and add them to cag_<ST>.json."""
import re, json, os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from net import get, sha256
from states import ST
import cag_findings as CF
from cag_build import download, fixurl
spec_parse = {"__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "cag_list_parse.py")}
exec(open(os.path.join(os.path.dirname(__file__), "cag_list_parse.py")).read(), spec_parse)
B = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
W = os.path.join(B, "_work")
UTS = {"AN": r"Andaman|A\s*&\s*N Islands|A&N Administration", "CH": r"Chandigarh", "LD": r"Lakshadweep", "DN": r"Dadra|Daman", "LA": r"Ladakh"}
LP = os.path.join(W, "union_civil.json")
if os.path.exists(LP):
    rows = json.load(open(LP))
else:
    rows = []
    for page in range(1, 8):
        h = get("https://cag.gov.in/en/audit-report?gt=50&udt=55&od=%3C%3D%3E%3D&yrf=2019&yrt=2027&page=" + str(page))
        p = spec_parse["parse"](h); rows += p
        last = max([int(x) for x in re.findall(r"page=(\d+)", h)] + [1])
        if page >= last or not p:
            break
    json.dump(rows, open(LP, "w"))
cand = [r for r in rows if r.get("pdf") and re.search(r"compliance|union territor", r["title"], re.I) and not re.search(r"Hindi", r["title"])]
print("candidates", len(cand), flush=True)
hits = {k: [] for k in UTS}
os.makedirs(os.path.join(B, "docs", "UNION"), exist_ok=True)
for r in cand:
    did = re.search(r"(\d+)$", r["details"]).group(1)
    dest = os.path.join(B, "docs", "UNION", "cag-%s.pdf" % did)
    try:
        if not os.path.exists(dest):
            e = download(fixurl(r["pdf"]), dest)
            if e:
                print("skip", did, e); continue
        txt = subprocess.run(["pdftotext", "-layout", dest, "-"], capture_output=True, timeout=600).stdout.decode("utf-8", "replace")
    except Exception as e:
        print("err", did, e); continue
    pages = txt.split("\f")
    for st, pat in UTS.items():
        fs = []
        for pi, t in enumerate(pages):
            for para in re.split(r"\n\s*\n", t):
                c = CF.clean(para)
                if len(c) < 120 or not re.search(pat, c):
                    continue
                am = CF.AMT.search(c)
                if not am or not re.search(r"\b(not|failed|irregular|excess|idle|unfruitful|loss|short|without|delay|avoidable|incomplete|diversion|wasteful|undue|blocked)\b", c, re.I):
                    continue
                num, unit = (am.group(1), am.group(2)) if am.group(1) else (am.group(3), am.group(4))
                f = {"text": c[:600], "page": pi + 1, "amount_rs": CF.to_rs(num, unit) if unit else None, "amount_text": CF.clean(am.group(0))}
                pm = CF.PARA.search(c) or CF.PARA2.search(c)
                if pm:
                    f["para"] = pm.group(1)
                dm = CF.DEPT.search(c)
                if dm:
                    f["department"] = CF.clean(dm.group(0))
                fs.append(f)
        if fs:
            m = re.search(r"Report\s*No\.?\s*(\d+)\s*of\s*(?:the\s*year\s*)?(\d{4})", r["title"], re.I)
            hits[st].append({"id": "cag-" + did, "title": r["title"], "report_no": ("Report No. %s of %s" % m.groups()) if m else None,
                             "year": int(m.group(2)) if m else None, "tabled_or_listed": r.get("date"), "audit_type": r.get("type"),
                             "sectors": ["union_civil_compliance"], "url": fixurl(r["pdf"]), "details": r["details"], "status": "official",
                             "tier": "Audit finding", "source": r["details"], "as_of": "2026-12-12", "scope_note": "Union Government (Civil) compliance report; findings are paragraphs that name this UT",
                             "local": "docs/UNION/cag-%s.pdf" % did, "sha256": sha256(dest), "findings": fs[:5],
                             "findings_method": "full-text scan for paragraphs naming the UT with an amount and an adverse finding"})
    print(did, {k: len(v) for k, v in hits.items()}, flush=True)
for st in list(UTS) + ["DD"]:
    key = "DN" if st == "DD" else st
    p = os.path.join(B, "cag_%s.json" % st)
    d = json.load(open(p)) if os.path.exists(p) else {"st": ST[st][0], "st_name": ST[st][1], "ST": st, "as_of": "2026-12-12", "source": "https://cag.gov.in/en/audit-report", "reports": []}
    ids = {x["id"] for x in d["reports"]}
    for h in hits[key]:
        if h["id"] not in ids:
            h2 = dict(h, st=ST[st][0], st_name=ST[st][1], ST=st); d["reports"].append(h2)
    d["method_union"] = "UTs without legislature are audited in Union Government (Civil) compliance reports; those reports (2019 on) were scanned for paragraphs naming the UT"
    json.dump(d, open(p, "w"), ensure_ascii=False)
print("done")
