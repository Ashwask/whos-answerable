import re, json, os, sys, html as H
sys.path.insert(0, os.path.dirname(__file__))
from net import get
OUT = os.path.join(os.path.dirname(__file__), "..", "reports", "_work", "cag_list.json")
STATES = {64: "AP", 65: "AR", 66: "AS", 67: "BR", 68: "CG", 69: "DL", 70: "GA", 71: "GJ", 72: "HR", 73: "HP", 74: "JK",
          75: "JH", 76: "KA", 77: "KL", 78: "MP", 79: "MH", 80: "MN", 81: "ML", 82: "MZ", 83: "NL", 84: "OD", 366: "PY",
          85: "PB", 86: "RJ", 87: "SK", 88: "TN", 93: "TS", 89: "TR", 90: "UP", 91: "UK", 92: "WB"}

def clean(s):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", s))).strip()

def parse(h):
    out = []
    for blk in h.split('<div class="AuditReportlisting">')[1:]:
        r = {}
        m = re.search(r'class="dtn">([^<]*)', blk); r["date"] = m.group(1).strip() if m else None
        m = re.search(r'class="reportType">\s*<span>([^<]*)', blk); r["type"] = m.group(1).strip() if m else None
        m = re.search(r'<h5>([^<]*)</h5>', blk); r["state_label"] = m.group(1).strip() if m else None
        m = re.search(r'<a href="(/en/audit-report/details/\d+)">(.*?)</a>\s*<p>(.*?)</p>', blk, re.S)
        if m:
            r["details"] = "https://cag.gov.in" + m.group(1); r["title"] = clean(m.group(2)); r["summary"] = clean(m.group(3))
        m = re.search(r'class="sectorDetail">(.*?)</div>\s*</div>', blk, re.S)
        r["sector"] = clean(m.group(1)).replace("Sector:", "").strip() if m else ""
        m = re.search(r'href="(https://[^"]+\.pdf)"[^>]*>Download Full Report', blk, re.I)
        r["pdf"] = m.group(1) if m else None
        if r.get("title"):
            out.append(r)
    return out

res = json.load(open(OUT)) if os.path.exists(OUT) else {}
for sid, ab in STATES.items():
    for gt in (49, 51):
        key = f"{ab}_{gt}"
        if key in res:
            continue
        rows = []; page = 1
        while True:
            u = f"https://cag.gov.in/en/audit-report?gt={gt}&state%5B%5D={sid}&od=%3C%3D%3E%3D&yrf=2019&yrt=2027&page={page}"
            try:
                h = get(u)
            except Exception as e:
                print("ERR", key, page, e); break
            p = parse(h); rows += p
            last = max([int(x) for x in re.findall(r'page=(\d+)', h)] + [1])
            if page >= last or not p:
                break
            page += 1
        res[key] = rows
        print(key, len(rows), flush=True)
        json.dump(res, open(OUT, "w"))
