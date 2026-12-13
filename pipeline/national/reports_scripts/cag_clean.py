import json, glob, os, re
B = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
JUNK = re.compile(r"^(Annexure|Appendix|Table\s*\d|Chart\s*\d|Description\s+Paragraph|Contents|TABLE OF CONTENTS|Sl\.?\s*No)|Description\s+Paragraph\s+Page|Referred to in Paragraph|This Report contains|This Report has been prepared|Preface|\.{5,}|Page\s+No\.", re.I)
STATES = re.compile(r"\b(Andhra|Bihar|Gujarat|Kerala|Odisha|Punjab|Rajasthan|Assam|Haryana|Karnataka|Maharashtra|Tamil Nadu|Uttar Pradesh|West Bengal)\b")
WORKS = re.compile(r"road|bridge|highway|PMGSY|water|pipeline|JJM|Jal Jeevan|sewer|drain|sanitation|toilet|waste|housing|house|PMAY|awas|building|construction|contract|work[s]?\\b|tender|project|municipal|ULB|panchayat|PRI|smart city|AMRUT|metro|infrastructure|DPR|asset|civil", re.I)
drop = 0; tot = 0
for f in glob.glob(os.path.join(B, "cag_*.json")):
    d = json.load(open(f))
    for r in d["reports"]:
        keep = []
        for x in r.get("findings", []):
            t = x["text"]
            nums = len(re.findall(r"\d", t)) / max(1, len(t))
            bad = JUNK.search(t) or nums > 0.18 or (r.get("scope_note") and len(set(STATES.findall(t))) >= 2)
            if bad:
                drop += 1
            else:
                x["works_related"] = bool(WORKS.search(t))
                at = x.get("amount_text")
                if at:
                    x["amount_text"] = re.sub(r"^[%`&=\u00a2]\s*", "\u20b9 ", at)
                if (r.get("findings_method") or "").startswith("OCR"):
                    x["ocr"] = True
                    x["verify"] = "OCR text: check wording and amount against the PDF page before publishing (rupee sign can be misread as 7 or %)"
                keep.append(x)
        r["findings"] = keep; tot += len(keep)
    d["reports"] = [r for r in d["reports"] if r.get("findings") or not r.get("scope_note")]
    json.dump(d, open(f, "w"), ensure_ascii=False)
print("dropped", drop, "kept", tot)
