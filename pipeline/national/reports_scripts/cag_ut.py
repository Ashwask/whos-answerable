import re, json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from net import get
import importlib.util
spec = importlib.util.spec_from_file_location("cl", os.path.join(os.path.dirname(__file__), "cag_list_parse.py"))
cl = importlib.util.module_from_spec(spec); spec.loader.exec_module(cl)
OUT = os.path.join(os.path.dirname(__file__), "..", "reports", "_work", "cag_ut.json")
Q = {"JK": ["Union Territory of Jammu", "Jammu and Kashmir"], "LA": ["Ladakh"], "AN": ["Andaman"], "CH": ["Chandigarh"],
     "LD": ["Lakshadweep"], "DN": ["Dadra", "Daman"], "DL": ["National Capital Territory"], "PY": ["Puducherry"]}
res = {}
for st, qs in Q.items():
    rows = {}
    for q in qs:
        page = 1
        while page < 8:
            u = "https://cag.gov.in/en/audit-report?title=" + urllib.parse.quote(q) + "&od=%3C%3D%3E%3D&yrf=2019&yrt=2027&page=" + str(page)
            h = get(u); p = cl.parse(h)
            for r in p: rows[r["details"]] = r
            last = max([int(x) for x in re.findall(r'page=(\d+)', h)] + [1])
            if page >= last or not p: break
            page += 1
    res[st] = list(rows.values()); print(st, len(res[st]), flush=True)
json.dump(res, open(OUT, "w"))
d = get("https://cag.gov.in/en/audit-report/details/125849")
open(os.path.join(os.path.dirname(OUT), "html", "detail_sample.html"), "w").write(d)
