"""Extract up to 5 findings from a CAG report PDF's overview / executive summary.
Usage as module: findings(pdf_path, st_abbr) -> (list, meta)"""
import re, subprocess, json, os
BASE = os.path.join(os.path.dirname(__file__), "..")
_DCS = json.load(open(os.path.join(BASE, "officials", "dcs.json")))
DIST = {}
for code, v in _DCS.items():
    DIST.setdefault(v.get("st_abbr"), []).append((v["dt_name"], int(code)))

HEAD = re.compile(r"^\s*(EXECUTIVE\s+SUMMARY|Executive\s+Summary|OVERVIEW|Overview|HIGHLIGHTS|Highlights|Audit\s+Summary|SUMMARY\s+OF\s+(MAJOR\s+)?(AUDIT\s+)?FINDINGS|Summary\s+of\s+(major\s+)?(audit\s+)?findings|Major\s+audit\s+findings|What\s+we\s+found|Key\s+findings|Audit\s+findings)\s*$", re.M)
END = re.compile(r"^\s*(CHAPTER[\s\-]*(I|1|ONE)\b|Chapter[\s\-]*(I|1)\b(?!\s*[\.\d])|INTRODUCTION\s*$|1\.1\s+(Introduction|Background))", re.M)
AMT = re.compile(r"(?:(?:₹|\bRs\.?|\bINR|[`%&=])\s*([\d,]*\d(?:\.\d+)?)\s*(crore|lakh|lakhs|cr\b|million|billion)?|([\d,]*\d(?:\.\d+)?)\s*(crore)(?!\s*(?:people|population|persons|households|beneficiaries|tonnes|litres|units)))")
PARA = re.compile(r"\((?:Paragraphs?|Paras?)\s*([\d\.]+(?:\s*(?:,|and|to|&)\s*[\d\.]+)*)\s*\)", re.I)
PARA2 = re.compile(r"(?:Paragraphs?|Paras?)\s+(\d+\.\d+(?:\.\d+)*)", re.I)
DEPT = re.compile(r"\b((?:[A-Z][a-z]+|and|&|,|\(|\))(?:\s+(?:[A-Z][a-z]+|and|&|of|\(|\)|[A-Z]{2,})){0,6}\s+Department)\b|\b(Department\s+of\s+(?:[A-Z][a-z]+|and|&|,)(?:\s+(?:[A-Z][a-z]+|and|&|of|,)){0,6})")
ULB = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2}\s+(?:Municipal Corporation|Municipal Council|Municipality|Nagar Nigam|Nagar Palika(?: Parishad)?|Nagar Panchayat|Town Panchayat|City Corporation|Development Authority|Smart City Limited|Cantonment Board))")
GP = re.compile(r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\s+(?:Gram Panchayat|Grama Panchayat|Village Panchayat))")

def to_rs(num, unit):
    try:
        v = float(num.replace(",", ""))
    except ValueError:
        return None
    u = (unit or "").lower().rstrip(".")
    mult = {"crore": 1e7, "cr": 1e7, "lakh": 1e5, "lakhs": 1e5, "million": 1e6, "billion": 1e9}.get(u, 1)
    return int(round(v * mult))

def pages_text(pdf, first=1, last=60):
    out = subprocess.run(["pdftotext", "-layout", "-f", str(first), "-l", str(last), pdf, "-"], capture_output=True, timeout=180)
    return out.stdout.decode("utf-8", "replace").split("\f")

import tempfile
def ocr_page(pdf, p):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", "200", "-gray", "-f", str(p), "-l", str(p), "-png", pdf, os.path.join(d, "pg")], capture_output=True, timeout=120)
        fs = [f for f in os.listdir(d) if f.endswith(".png")]
        if not fs:
            return ""
        r = subprocess.run(["tesseract", os.path.join(d, fs[0]), "-", "-l", "eng", "--psm", "4"], capture_output=True, timeout=180)
        return r.stdout.decode("utf-8", "replace")

def clean(s):
    s = re.sub(r"-\n\s*", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace("—", ", ").replace("–", " to ").replace("‒", "-")
    return s

def findings(pdf, st):
    pages = pages_text(pdf)
    meta = {"pages_read": len(pages), "ocr": False}
    total = sum(len(t.strip()) for t in pages)
    if total < 3000:
        meta["ocr"] = True
        hit = [i for i, t in enumerate(pages[:40]) if HEAD.search(t)]
        rng = range(hit[0], min(len(pages), hit[0] + 9)) if hit else range(3, min(len(pages), 15))
        for i in rng:
            pages[i] = ocr_page(pdf, i + 1)
    # locate summary section
    start = None
    for i, t in enumerate(pages[:40]):
        if HEAD.search(t) and not re.search(r"Table of Contents|TABLE OF CONTENTS|^\s*Contents\s*$", t, re.M):
            # avoid table-of-contents lines with dotted leaders / page nos
            m = HEAD.search(t)
            line = t[m.start():t.find("\n", m.end()) if t.find("\n", m.end()) > 0 else len(t)]
            if re.search(r"\.{4,}|\s\d{1,3}\s*$", line):
                continue
            start = i; break
    if start is None and not meta["ocr"]:
        full = pages_text(pdf, 1, 400)
        for i, t in enumerate(full):
            if i < 40:
                continue
            m = HEAD.search(t)
            if m and not re.search(r"\.{4,}", t[m.start():m.end() + 80]):
                pages = full; start = i; meta["section_search"] = "full document"; break
    if start is None:
        meta["section"] = None
        return [], meta
    end = min(len(pages), start + 15)
    for j in range(start + 1, min(len(pages), start + 25)):
        if END.search(pages[j][:400]):
            end = j; break
    meta["section"] = "pages %d to %d" % (start + 1, end)
    cands = []
    for pi in range(start, end):
        txt = pages[pi]
        if re.search(r"[ऀ-ॿ]{20,}", txt):
            continue
        paras = re.split(r"\n\s*\n", txt)
        for p in paras:
            c = clean(p)
            if len(c) < 80:
                continue
            am = AMT.search(c)
            pm = PARA.search(c) or PARA2.search(c)
            score = (2 if am else 0) + (2 if pm else 0) + (1 if re.search(r"\b(not|failed|irregular|excess|idle|unfruitful|loss|short|without|delay|avoidable|incomplete|diversion|wasteful|undue)\b", c, re.I) else 0)
            if score < 3:
                continue
            cands.append((score, pi, c, am, pm))
    cands.sort(key=lambda x: (-x[0], x[1]))
    out, seen = [], set()
    dists = DIST.get(st, [])
    for score, pi, c, am, pm in cands:
        key = c[:60]
        if key in seen:
            continue
        seen.add(key)
        text = c
        if len(text) > 600:
            # keep the sentence(s) with the amount
            sents = re.split(r"(?<=[\.;])\s+(?=[A-Z])", c)
            keep = [s for s in sents if AMT.search(s) or PARA.search(s)] or sents[:2]
            text = " ".join(keep)[:600]
        if not re.search(r"[A-Za-z]{4}", text):
            continue
        f = {"text": text, "page": pi + 1}
        if am:
            num, unit = (am.group(1), am.group(2)) if am.group(1) else (am.group(3), am.group(4))
            if unit or not re.match(r"(19|20)\d\d$", num):
                f["amount_rs"] = to_rs(num, unit)
            f["amount_text"] = clean(am.group(0))
        if pm:
            f["para"] = pm.group(1).strip().rstrip(".")
        dm = DEPT.search(c)
        if dm:
            f["department"] = clean(dm.group(0))
        nd = [(n, code) for n, code in dists if len(n) > 3 and re.search(r"\b" + re.escape(n) + r"\b", c)]
        if nd:
            f["districts"] = [{"dt": code, "dt_name": n} for n, code in nd[:5]]
        u = ULB.findall(c)
        if u:
            f["ulbs"] = sorted(set(u))[:5]
        g = GP.findall(c)
        if g:
            f["gps"] = sorted(set(g))[:5]
        out.append(f)
        if len(out) >= 5:
            break
    out.sort(key=lambda f: f["page"])
    return out, meta

if __name__ == "__main__":
    import sys
    r, m = findings(sys.argv[1], sys.argv[2])
    print(json.dumps(m)); print(json.dumps(r, indent=1, ensure_ascii=False))
