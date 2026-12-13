import json, sys
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports_scripts")
from states import ST
OUT = "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports/"
C = "2026-12-12"
def P(name, url, owner, kind, pub, mr, fmts):
    return {"name": name, "url": url, "owner": owner, "kind": kind, "publishes": pub, "machine_readable": mr, "formats": fmts, "status": "official", "checked": C}
D = {}
D["KA"] = dict(
 sfc={"name": "Fifth State Finance Commission (Karnataka)", "number": 5, "year": None, "url": None, "status": "np", "checked": C,
      "note": "Fifth SFC constituted 11 Oct 2023; its report on Greater Bengaluru city corporations was reported submitted in 2026, but no official copy was found online. Fourth SFC report (award 2018-19 to 2022-23) also not found on an official Karnataka site."},
 portals=[
  P("Karnataka Public Procurement Portal (KPPP)", "https://kppp.karnataka.gov.in/", "e-Procurement Cell, Govt of Karnataka", "procurement portal", "State department tenders and award notices", "partial", ["HTML"]),
  P("Khajane II", "https://k2.karnataka.gov.in/", "Treasury Department, Govt of Karnataka", "budget/finance portal", "State treasury integrated financial management system, challan and payment status, public dashboard", "no", ["HTML"]),
  P("Finance Department, Govt of Karnataka", "https://finance.karnataka.gov.in/", "Finance Department", "budget/finance portal", "Budget documents, medium term fiscal plan, finance circulars", "no", ["PDF","HTML"]),
  P("Rural Development and Panchayat Raj Department", "https://rdpr.karnataka.gov.in/", "RDPR Department", "scheme MIS", "RDPR schemes, circulars, annual reports", "no", ["PDF","HTML"]),
  P("Integrated Public Grievance Redressal System (iPGRS)", "https://ipgrs.karnataka.gov.in/", "Govt of Karnataka", "grievance", "Citizen grievance registration and tracking", "no", ["HTML"]),
  P("Sakala", "https://sakala.kar.nic.in/", "Sakala Mission, Govt of Karnataka", "works monitoring dashboard", "Time bound public service delivery status and department-wise disposal reports", "partial", ["HTML"]),
  P("RTI Online Karnataka", "https://rtionline.karnataka.gov.in/", "Govt of Karnataka", "grievance", "Online RTI application filing and tracking", "no", ["HTML"]),
  P("Bhoomi Land Records", "https://landrecords.karnataka.gov.in/", "Revenue Department (Bhoomi Monitoring Cell)", "GIS portal", "Land records (RTC) and revenue services", "no", ["HTML"]),
 ],
 blocked=["kgis.ksrsac.in: HTTP 403 to our user agent (state GIS portal KGIS not checked)", "pwd.karnataka.gov.in, dma.karnataka.gov.in, panchatantra.kar.nic.in: no response or DNS failure on 2026-12-12"],
 notes="Python TLS store lacks some intermediate certs for karnataka.gov.in; verified with curl (system trust store, verification on). No state open data portal found.")
D["TN"] = dict(
 sfc={"name": "Sixth State Finance Commission report (Tamil Nadu)", "number": 6, "year": "2022", "url": "https://financedept.tn.gov.in/en/my-documents/2020/07/SixthStateFin-MainReport-TEXT-English.pdf", "status": "official", "checked": C,
      "note": "Main report on Finance Department site; Action Taken Report at https://financedept.tn.gov.in/en/my-documents/2020/07/ATR-ENGLISH-FINAL-COPY-PDF.pdf. Seventh SFC constituted (tnsfc.tn.gov.in), report not yet published."},
 portals=[
  P("Tamil Nadu Government e-Procurement (tntenders)", "https://tntenders.gov.in/", "Govt of Tamil Nadu (NIC GePNIC)", "procurement portal", "State tenders, corrigenda and award of contract (AOC) notices", "partial", ["HTML"]),
  P("Tamil Nadu Finance Department", "https://financedept.tn.gov.in/en/", "Finance Department", "budget/finance portal", "Budget documents, white paper, SFC reports and ATRs, policy notes", "no", ["PDF","HTML"]),
  P("Kalanjiyam (Treasuries and Accounts)", "https://www.karuvoolam.tn.gov.in/", "Treasuries and Accounts Department", "budget/finance portal", "IFHRMS treasury portal and public reports", "no", ["HTML"]),
  P("TNGIS", "https://tngis.tn.gov.in/", "Tamil Nadu e-Governance Agency", "GIS portal", "State spatial data infrastructure web GIS", "partial", ["HTML"]),
  P("TN Urban Tree (Municipal Administration)", "https://www.tnurbantree.tn.gov.in/", "Municipal Administration and Water Supply Department", "scheme MIS", "Urban local body information, budgets and services portal", "no", ["HTML","PDF"]),
  P("Rural Development and Panchayat Raj Department", "https://tnrd.tn.gov.in/", "RD and PR Department", "scheme MIS", "Rural schemes, panchayat information, SFC devolution pages", "no", ["HTML","PDF"]),
  P("Highways Department", "https://www.tnhighways.tn.gov.in/", "Highways and Minor Ports Department", "works monitoring dashboard", "State road network, projects and policy notes", "no", ["HTML","PDF"]),
  P("TWAD Board", "https://www.twadboard.tn.gov.in/", "Tamil Nadu Water Supply and Drainage Board", "scheme MIS", "Water supply schemes and project status", "no", ["HTML"]),
  P("Chief Minister's Helpline", "https://cmhelpline.tnega.org/", "Govt of Tamil Nadu (TNeGA)", "grievance", "Citizen grievance portal", "no", ["HTML"]),
  P("Tamil Nadu State Finance Commission", "https://tnsfc.tn.gov.in/", "Tamil Nadu State Finance Commission", "budget/finance portal", "SFC reports, annexures and commission notices", "no", ["PDF","HTML"]),
 ],
 blocked=["tnrtionline.tn.gov.in: no response on 2026-12-12"],
 notes="No state open data portal found.")
D["KL"] = dict(
 sfc={"name": "Seventh State Finance Commission, first report (Kerala)", "number": 7, "year": "2026", "url": "https://sfc.kerala.gov.in/docs/reports/sfc-7-report-january2026-report-1.pdf", "status": "official", "checked": C,
      "note": "First (one year) report dated January 2026; Action Taken Report at https://sfc.kerala.gov.in/docs/reports/sfc-7-report-actiontaken-january2026.pdf. Server returns 500 on byte-range requests; full GET works."},
 portals=[
  P("Kerala Government e-Procurement", "https://etenders.kerala.gov.in/", "Govt of Kerala (NIC GePNIC)", "procurement portal", "State tenders and award of contract notices", "partial", ["HTML"]),
  P("Kerala Budget", "https://budget.kerala.gov.in/", "Finance Department", "budget/finance portal", "Budget speech, demands for grants, medium term fiscal policy", "no", ["PDF","HTML"]),
  P("Finance Department, Govt of Kerala", "https://www.finance.kerala.gov.in/", "Finance Department", "budget/finance portal", "Government orders, circulars, budget documents", "no", ["PDF","HTML"]),
  P("Department of Treasuries", "https://www.treasury.kerala.gov.in/", "Treasuries Department", "budget/finance portal", "Treasury services portal", "no", ["HTML"]),
  P("Local Self Government Department", "https://lsgkerala.gov.in/", "LSGD Kerala", "scheme MIS", "Local body data, plan allocations, orders", "partial", ["HTML","PDF"]),
  P("Kerala State Planning Board", "https://spb.kerala.gov.in/", "State Planning Board", "works monitoring dashboard", "Economic Review, plan documents, plan monitoring", "no", ["PDF","HTML"]),
  P("Kerala Infrastructure Investment Fund Board (KIIFB)", "https://www.kiifb.org/", "KIIFB", "works monitoring dashboard", "Approved infrastructure projects and progress", "partial", ["HTML"]),
  P("Kerala PWD", "https://pwd.kerala.gov.in/", "Public Works Department", "works monitoring dashboard", "PWD works, roads and buildings information", "no", ["HTML"]),
  P("Kerala Water Authority", "https://kwa.kerala.gov.in/", "Kerala Water Authority", "scheme MIS", "Water supply schemes and services", "no", ["HTML"]),
  P("State Finance Commission, Kerala", "https://sfc.kerala.gov.in/", "Finance Department", "budget/finance portal", "SFC reports and action taken reports", "no", ["PDF"]),
  P("CMO Kerala", "https://cmo.kerala.gov.in/", "Chief Minister's Office", "grievance", "CM's public grievance redressal", "no", ["HTML"]),
 ],
 blocked=["sulekha.kerala.gov.in, geoportal.kerala.gov.in, ksdi.kerala.gov.in: no response on 2026-12-12"],
 notes="No state open data portal found.")
D["AP"] = dict(
 sfc={"name": "Fifth State Finance Commission report 2025 to 2030 (Andhra Pradesh)", "number": 5, "year": "2024", "url": "https://apfinance.gov.in/images/V_SFC_report_2025_2030.pdf", "status": "official", "checked": C,
      "note": "Presented 31 Dec 2024. Fourth SFC report https://apfinance.gov.in/images/IV_SFC_Final_Report.pdf and its ATR https://apfinance.gov.in/images/Action_Taken_Report_4th_SFC.pdf also on AP Finance."},
 portals=[
  P("AP e-Procurement", "https://tender.apeprocurement.gov.in/", "APTS, Govt of Andhra Pradesh", "procurement portal", "State tenders and award details", "partial", ["HTML"]),
  P("AP Finance", "https://apfinance.gov.in/", "Finance Department", "budget/finance portal", "Budget documents, SFC reports, fiscal statements", "no", ["PDF","HTML"]),
  P("CFMS", "https://cfms.ap.gov.in/", "Finance Department (APCFSS)", "budget/finance portal", "Comprehensive Financial Management System, public reports", "no", ["HTML"]),
  P("APCFSS", "https://apcfss.in/", "AP Centre for Financial Systems and Services", "budget/finance portal", "Finance systems agency, budget and treasury reports", "no", ["HTML"]),
  P("Real Time Governance Society (RTGS)", "https://rtgs.ap.gov.in/", "RTGS, Govt of Andhra Pradesh", "works monitoring dashboard", "Real time governance dashboards", "partial", ["HTML"]),
  P("AP Data Lake", "https://data.ap.gov.in/", "RTGS", "open data portal", "State data lake; redirects to a citizen login page, so open access was not confirmed", "no", ["HTML"]),
  P("PGRS", "https://pgrs.ap.gov.in/", "Govt of Andhra Pradesh", "grievance", "Public grievance redressal system", "no", ["HTML"]),
  P("AP Space Applications Centre", "https://apsac.ap.gov.in/", "ITE and C Department", "GIS portal", "State GIS and remote sensing services", "no", ["HTML"]),
  P("Commissioner and Director of Municipal Administration", "https://cdma.ap.gov.in/", "MA and UD Department", "scheme MIS", "ULB data, budgets and scheme progress", "partial", ["HTML","PDF"]),
 ],
 blocked=["dashboard.ap.gov.in, core.ap.gov.in: no response on 2026-12-12"],
 notes="AP Data Lake requires login for data access; listed for completeness only.")
D["TS"] = dict(
 sfc={"name": "Telangana State Finance Commission", "number": 2, "year": None, "url": None, "status": "np", "checked": C,
      "note": "No SFC report found published on an official Telangana site. First Telangana SFC report (submitted 2020) and second SFC (constituted for 2025 to 2030) not found online."},
 portals=[
  P("Telangana Open Data Portal", "https://data.telangana.gov.in/", "ITE and C Department", "open data portal", "Department datasets for download", "yes", ["CSV","HTML"]),
  P("Telangana e-Procurement", "https://tender.telangana.gov.in/", "Govt of Telangana", "procurement portal", "State tenders and award details", "partial", ["HTML"]),
  P("Telangana Finance Department", "https://finance.telangana.gov.in/", "Finance Department", "budget/finance portal", "Budget documents, GOs, fiscal statements", "no", ["PDF","HTML"]),
  P("Telangana Remote Sensing Applications Centre (TGRAC)", "https://tgrac.telangana.gov.in/", "Planning Department", "GIS portal", "State GIS and remote sensing services", "no", ["HTML"]),
 ],
 blocked=["ifmis.telangana.gov.in: login only, not used", "tsdps.telangana.gov.in: TLS hostname mismatch", "cdma.telangana.gov.in: 404", "prajavani.telangana.gov.in: no response"],
 notes="Thin list: several Telangana department sites failed or were login gated on 2026-12-12.")
D["PY"] = dict(
 sfc={"name": "Puducherry Finance Commission", "number": None, "year": None, "url": None, "status": "np", "checked": C,
      "note": "No Puducherry finance commission report for local bodies found on an official site."},
 portals=[
  P("Puducherry e-Procurement", "https://pudutenders.gov.in/", "Govt of Puducherry (NIC GePNIC)", "procurement portal", "UT tenders and award of contract notices", "partial", ["HTML"]),
  P("Finance Department, Govt of Puducherry", "https://finance.py.gov.in/", "Finance Department", "budget/finance portal", "Budget documents and finance orders", "no", ["PDF","HTML"]),
  P("Local Administration Department", "https://lad.py.gov.in/", "Local Administration Department", "scheme MIS", "Municipalities and commune panchayats information", "no", ["HTML","PDF"]),
  P("Public Works Department, Puducherry", "https://pwd.py.gov.in/", "Public Works Department", "works monitoring dashboard", "PWD works, roads and water supply information", "no", ["HTML"]),
  P("Govt of Puducherry portal", "https://py.gov.in/", "Govt of Puducherry", "budget/finance portal", "Department directory, orders and proactive disclosures", "no", ["HTML"]),
 ],
 blocked=[], notes="UT with legislature; no open data portal found.")
D["GA"] = dict(
 sfc={"name": "Goa State Finance Commission", "number": None, "year": None, "url": None, "status": "np", "checked": C,
      "note": "No SFC report found on an official Goa site; CAG State Finances reports note later SFCs were not constituted."},
 portals=[
  P("Goa e-Procurement", "https://eprocure.goa.gov.in/", "Govt of Goa (NIC GePNIC)", "procurement portal", "State tenders and award of contract notices", "partial", ["HTML"]),
  P("Goa Finance Department", "https://www.goa.gov.in/department/finance/", "Finance Department", "budget/finance portal", "Budget documents and finance circulars", "no", ["PDF","HTML"]),
  P("Public Works Department, Goa", "https://pwd.goa.gov.in/", "Public Works Department", "works monitoring dashboard", "PWD works, roads and water supply information", "no", ["HTML"]),
  P("Goa Online", "https://goaonline.gov.in/", "Govt of Goa", "scheme MIS", "Citizen services portal", "no", ["HTML"]),
  P("Govt of Goa portal", "https://www.goa.gov.in/", "Govt of Goa", "budget/finance portal", "Department directory and proactive disclosures", "no", ["HTML"]),
 ],
 blocked=["finance.goa.gov.in, dma.goa.gov.in: no response or DNS failure"], notes="No open data portal found.")
D["MH"] = dict(
 sfc={"name": "Maharashtra State Finance Commission", "number": None, "year": None, "url": None, "status": "np", "checked": C,
      "note": "No SFC report found published on an official Maharashtra site."},
 portals=[
  P("Maharashtra e-Tenders", "https://mahatenders.gov.in/", "Govt of Maharashtra (NIC GePNIC)", "procurement portal", "State tenders and award of contract notices", "partial", ["HTML"]),
  P("BEAMS", "https://beams.mahakosh.gov.in/", "Finance Department (Directorate of Accounts and Treasuries)", "budget/finance portal", "Budget estimation, allocation and release monitoring", "partial", ["HTML"]),
  P("Mahakosh", "https://mahakosh.maharashtra.gov.in/", "Directorate of Accounts and Treasuries", "budget/finance portal", "Treasury portal and reports", "no", ["HTML"]),
  P("Government Resolutions (GR) portal", "https://gr.maharashtra.gov.in/", "Govt of Maharashtra", "budget/finance portal", "All department GRs including sanctions and fund releases", "partial", ["PDF","HTML"]),
  P("Public Works Department, Maharashtra", "https://pwd.maharashtra.gov.in/", "Public Works Department", "works monitoring dashboard", "PWD works, circulars, road information", "no", ["HTML","PDF"]),
  P("Urban Development Department", "https://urban.maharashtra.gov.in/", "Urban Development Department", "scheme MIS", "Urban schemes, GRs, ULB information", "no", ["HTML","PDF"]),
  P("Rural Development and Panchayat Raj Department", "https://rdd.maharashtra.gov.in/", "Rural Development Department", "scheme MIS", "Rural schemes and GRs", "no", ["HTML","PDF"]),
  P("Aaple Sarkar", "https://aaplesarkar.mahaonline.gov.in/", "Govt of Maharashtra", "grievance", "Citizen services and grievance portal", "no", ["HTML"]),
 ],
 blocked=["mrsac.gov.in: timeout (state GIS)", "mahapwd.gov.in: no response"], notes="No state open data portal found.")
for k, v in D.items():
    st, nm = ST[k]
    o = {"st": st, "st_name": nm, "ST": k, "as_of": C, "sfc": v["sfc"], "portals": v["portals"], "notes": v["notes"], "blocked": v["blocked"]}
    s = json.dumps(o, ensure_ascii=False, indent=1)
    assert "—" not in s and "–" not in s
    open(OUT + f"portals_{k}.json", "w").write(s)
    print(k, len(v["portals"]))
