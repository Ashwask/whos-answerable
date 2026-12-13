import json, os, sys, re, glob
sys.path.insert(0, os.path.dirname(__file__))
from states import ST
B = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "reports"))
C = "2026-12-12"

def P(name, url, owner, kind, publishes, mr, formats, checked=C, note=None):
    d = {"name": name, "url": url, "owner": owner, "kind": kind, "scope": "national, filter by state", "publishes": publishes,
         "machine_readable": mr, "formats": formats, "status": "official", "checked": checked}
    if note:
        d["note"] = note
    return d

NAT = [
    P("eGramSwaraj", "https://egramswaraj.gov.in", "Ministry of Panchayati Raj", "works monitoring dashboard", "GP plans (GPDP), works, physical and financial progress, PFMS payments per gram panchayat", "partial", ["HTML", "XLS"]),
    P("AuditOnline", "https://auditonline.gov.in", "Ministry of Panchayati Raj", "audit portal", "Audit reports and observations of panchayat accounts by state local fund auditors", "partial", ["HTML"]),
    P("Meri Panchayat", "https://meripanchayat.gov.in", "Ministry of Panchayati Raj", "scheme MIS", "GP profiles, elected representatives, works and finances for citizens", "no", ["HTML"]),
    P("Local Government Directory (LGD)", "https://lgdirectory.gov.in", "Ministry of Panchayati Raj", "open data portal", "Official codes for states, districts, blocks, GPs, ULBs", "yes", ["CSV", "XLS", "API"]),
    P("Jal Jeevan Mission dashboard (IMIS reports)", "https://ejalshakti.gov.in/jjmreport/JJMIndia.aspx", "Ministry of Jal Shakti, DDWS", "works monitoring dashboard", "Household tap connections, scheme and village status by state, district, village", "partial", ["HTML", "XLS"]),
    P("Jal Jeevan Mission", "https://jaljeevanmission.gov.in", "Ministry of Jal Shakti, DDWS", "scheme MIS", "Mission guidelines, state action plans, progress", "no", ["HTML", "PDF"]),
    P("PMGSY (Department of Rural Development)", "https://pmgsy.dord.gov.in", "Ministry of Rural Development", "scheme MIS", "PMGSY guidelines, sanctions and links to OMMAS road and work progress reports", "partial", ["HTML", "PDF"]),
    P("OMMAS (PMGSY Online Management, Monitoring and Accounting System)", "https://omms.nic.in", "NRIDA, Ministry of Rural Development", "works monitoring dashboard", "Road-wise PMGSY sanctions, contractors, progress, quality monitor grades", "partial", ["HTML", "XLS"], checked="unreachable from collector 2026-12-12 (DNS)", note="listed from the PMGSY portal; recheck"),
    P("MGNREGA public data portal", "https://nrega.nic.in", "Ministry of Rural Development", "works monitoring dashboard", "Works, job cards, muster rolls, expenditure by GP", "partial", ["HTML", "XLS"], checked="HTTP 503 on 2026-12-12"),
    P("CityFinance", "https://cityfinance.in", "MoHUA / NIUA", "budget/finance portal", "Audited annual accounts, budgets and credit ratings of ULBs", "yes", ["XLS", "PDF", "API"]),
    P("Smart Cities Open Data Portal", "https://smartcities.data.gov.in", "MoHUA", "open data portal", "Datasets published by the 100 Smart City SPVs", "yes", ["CSV", "API"]),
    P("AMRUT", "https://amrut.mohua.gov.in", "MoHUA", "scheme MIS", "State Annual Action Plans, project progress for water supply and sewerage in AMRUT cities", "partial", ["HTML", "PDF"]),
    P("PMAY (Urban)", "https://pmay-urban.gov.in", "MoHUA", "scheme MIS", "Houses sanctioned, grounded, completed by state and city", "partial", ["HTML"]),
    P("Swachh Bharat Mission (Grameen) state dashboard", "https://sbm.gov.in/sbmgdashboard/statesdashboard.aspx", "Ministry of Jal Shakti, DDWS", "works monitoring dashboard", "ODF Plus status, solid and liquid waste management assets by state, district, village", "partial", ["HTML"]),
    P("Swachh Bharat Mission (Urban)", "https://sbmurban.org", "MoHUA", "scheme MIS", "ULB-wise toilets, solid waste processing, Swachh Survekshan results", "partial", ["HTML"]),
    P("Open Government Data Platform", "https://www.data.gov.in", "MeitY / NIC", "open data portal", "Datasets from central and state departments (filter by state); Government Open Data License India", "yes", ["CSV", "JSON", "API"]),
    P("Central Public Procurement Portal", "https://eprocure.gov.in/cppp/", "Department of Expenditure", "procurement portal", "Tenders and awards of central and many state entities", "partial", ["HTML"]),
    P("CAG audit reports", "https://cag.gov.in/en/audit-report", "Comptroller and Auditor General of India", "audit portal", "All CAG audit reports, filterable by state, sector, type, year", "partial", ["PDF", "HTML"]),
    P("Open Budgets India", "https://openbudgetsindia.org", "CivicDataLab (openly licensed, CC BY 4.0)", "budget/finance portal", "Machine-readable state and union budget documents", "yes", ["CSV", "XLS"]),
]

def load(p):
    return json.load(open(p)) if os.path.exists(p) else None

def dash(o):
    if isinstance(o, str):
        return o.replace("—", ", ").replace("–", " to ").replace("‒", "-").replace("―", ", ")
    if isinstance(o, list):
        return [dash(x) for x in o]
    if isinstance(o, dict):
        return {k: dash(v) for k, v in o.items()}
    return o

for st, (code, name) in ST.items():
    # DD shares DN (merged UT, LGD 38)
    if st == "DD":
        for kind in ("annual", "dpr", "portals"):
            src = os.path.join(B, "%s_DN.json" % kind)
            if os.path.exists(src):
                d = json.load(open(src)); d["ST"] = "DD"; d["note_dd"] = "Same merged UT as DN (LGD 38); copied from %s_DN.json" % kind
                json.dump(d, open(os.path.join(B, "%s_DD.json" % kind), "w"), ensure_ascii=False)
    p = os.path.join(B, "portals_%s.json" % st)
    d = load(p) or {"st": code, "st_name": name, "ST": st, "as_of": C, "sfc": {"status": "np", "note": "not yet researched; state collector did not reach this state"}, "portals": [], "notes": "state-specific portals not collected in this run"}
    d["national_portals"] = NAT
    json.dump(d, open(p, "w"), ensure_ascii=False)

for f in glob.glob(os.path.join(B, "*.json")):
    d = json.load(open(f))
    d = dash(d)
    s = json.dumps(d, ensure_ascii=False)
    s = s.replace('"amount_text": "`', '"amount_text": "₹')
    open(f, "w").write(s)
print("ok")
