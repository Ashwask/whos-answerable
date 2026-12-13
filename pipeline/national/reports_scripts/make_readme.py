import json, os, sys, glob
sys.path.insert(0, os.path.dirname(__file__))
from states import ST
B = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))

def L(p):
    p = os.path.join(B, p)
    return json.load(open(p)) if os.path.exists(p) else None

rows, tot = [], {"cag": 0, "cagf": 0, "fnd": 0, "por": 0, "sfc": 0, "dpr": 0, "ann": 0, "fig": 0, "pdf": 0}
for st, (code, name) in ST.items():
    c = L("cag_%s.json" % st) or {"reports": []}
    cr = c["reports"]; cf = sum(1 for r in cr if r.get("findings")); fn = sum(len(r.get("findings", [])) for r in cr)
    p = L("portals_%s.json" % st) or {}
    po = len(p.get("portals", [])); sfc = (p.get("sfc") or {}).get("status") == "official"
    d = L("dpr_%s.json" % st) or {}; dp = len(d.get("projects", []))
    a = L("annual_%s.json" % st) or {}; an = len(a.get("reports", [])); fg = sum(len(x.get("figures", [])) for x in a.get("reports", []))
    pdfs = len(glob.glob(os.path.join(B, "docs", st, "*.pdf")))
    for k, v in zip(tot, [len(cr), cf, fn, po, int(sfc), dp, an, fg, pdfs]):
        tot[k] += v
    rows.append("| %s | %s | %d | %d | %d | %d | %s | %d | %d | %d | %d |" % (st, name, len(cr), cf, fn, po, "yes" if sfc else "no", dp, an, fg, pdfs))

hdr = """# Reports library (Who's Answerable)

As of 2026-12-12. Per-state index of official documents behind public works, so every state page can show and cite them, and so CAG audit findings can be shown at the "Audit finding" evidence tier.

## Files
- `cag_<ST>.json`: CAG audit reports from 2019 on touching roads, PMGSY, water supply / JJM, urban local bodies, panchayats, smart cities, housing, sanitation, AMRUT, metro, plus the combined state compliance reports (General / Social / Economic sector) that carry works paragraphs. Each report: title, report_no, year, audit_type, sectors, url (PDF on CAG's CDN), details (cag.gov.in page), status "official", tier "Audit finding", and up to 5 `findings` {text, page, amount_rs, amount_text, para?, department?, districts [{dt, dt_name}]?, ulbs?, gps?}.
- `annual_<ST>.json`: department annual reports / outcome or performance budgets (PWD, RDPR, UDD, PHED) with published figures and page numbers.
- `dpr_<ST>.json`: public DPRs and project documents (Smart Cities, AMRUT, metro, major state road and water projects).
- `portals_<ST>.json`: latest State Finance Commission report (`sfc`), state-specific open data / works monitoring / budget / procurement portals (`portals`), and national portals filterable by state (`national_portals`, same list for every state). Each portal has machine_readable yes / partial / no.
- `docs/<ST>/`: downloaded PDFs; every record that has a local copy carries `local` and `sha256`. `docs/UNION/` (23 PDFs) holds Union Government (Civil) compliance reports used for UTs without a legislature.
- DN and DD are the same merged UT (LGD 38); DD files are copies of DN.

## Method
- CAG: cag.gov.in/en/audit-report listing filtered by state (Government type State and Local Bodies) and year 2019 to 2027, 1 request per second, UA "whos-answerable-civic/0.1 (transparency research)". Sector keyword filter on title and summary; Hindi / regional language duplicate entries dropped (English kept).
- Findings: for the top 6 reports per state (works-sector first, newest first) the PDF was downloaded and the Executive Summary / Overview pages located; paragraphs carrying an amount and an adverse word were kept verbatim (whitespace normalised). Scanned PDFs (common for Tamil Nadu) were OCR'd with tesseract on the summary pages only, so OCR text may carry small character errors: check against the PDF page before quoting. `page` is the PDF page number, not the printed folio. `para` is present only where the summary cites a paragraph. `districts` are matched against LGD district names from officials/dcs.json and may include districts named only as context. Findings are as stated by CAG; they are audit observations, which the government may have contested in replies recorded in the full report.
- Each finding carries `works_related` (true when it mentions roads, water, sanitation, housing, buildings, contracts, ULBs, panchayats, projects and similar; 410 of 709). Combined state compliance reports also yield findings on other sectors (tax, transport, welfare), which are kept but marked false. 43 findings come from OCR and carry `ocr: true` and a `verify` note: OCR can read the rupee sign as "7" or "%", so check the amount on the cited PDF page before publishing.
- Reports beyond the per-state extraction budget are listed with url and a `findings_note`; their PDFs were not downloaded. Some reports have no locatable Executive Summary / Overview (bilingual or image-only PDFs): those have empty findings and say so in `findings_method`.
- UTs without a legislature (AN, CH, LD, DN/DD, LA) have no state-wise CAG listing; Union Government (Civil) compliance reports from 2019 on were scanned for paragraphs naming the UT. J&K UT reports (after 31 Oct 2019) are listed by CAG under the "Jammu and Kashmir State" label and are included in cag_JK.json. Ladakh appears in combined J&K and Ladakh UT Finances reports.
- Annual / DPR / portals: collected by four research sub-runs from official government sites; every URL was checked to resolve on 2026-12-12; figures are read from the cited document with page numbers.

## Coverage
| ST | State / UT | CAG reports | with findings | findings | state portals | SFC report | DPR / project docs | annual reports | figures | PDFs |
|---|---|---|---|---|---|---|---|---|---|---|
"""
foot = "| **Total** | | %(cag)d | %(cagf)d | %(fnd)d | %(por)d | %(sfc)d | %(dpr)d | %(ann)d | %(fig)d | %(pdf)d |\n" % tot
extra = open(os.path.join(B, "_work", "README_notes.md")).read() if os.path.exists(os.path.join(B, "_work", "README_notes.md")) else ""
open(os.path.join(B, "README.md"), "w").write(hdr + "\n".join(rows) + "\n" + foot + "\n" + extra)
print(json.dumps(tot))
