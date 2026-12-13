import json, sys
B="/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/"
sys.path.insert(0,B+"reports_scripts")
from states import ST; from net import sha256
C="2026-12-12"
def F(metric,value,unit,period,page,quote): return {"metric":metric,"value":value,"unit":unit,"period":period,"page":page,"quote":quote}
APOB="https://apfinance.gov.in/...Bud@et26-27/documents/Volume-VII-1.pdf"
D={}
D["AP"]=[
 {"dept":"RDPR","dept_name":"Panchayat Raj Engineering Department (Panchayat Raj and Rural Development)","title":"Outcome Budget 2026-27 (Volume VII/1): Panchayat Raj Engineering Department","year":"2026-27","doc_type":"Outcome Budget","url":APOB,"status":"official","checked":C,"local":"docs/AP/outcome_budget_2026_27.pdf","sha256":sha256(B+"reports/docs/AP/outcome_budget_2026_27.pdf"),
  "figures":[F("budget estimate, department total",226969.81,"Rs lakh","2026-27",260,"Total 2269,69.81"),
   F("target: construction/upgradation of all weather roads, Panchayat Raj Roads",4740,"km (target)","2026-27",259,"Construction/upgradati on of all weather roads - Black top/cc Kilometers 4740"),
   F("target: repairs to rural roads",2830,"km (target)","2026-27",259,"Repairs to rural roads Kilometers 2830"),
   F("target: AIIB AP Rural Road Project, all weather roads",820,"km (target)","2026-27",259,"Construction of all weather roads - Black top/cc Kilometers 820")]},
 {"dept":"PHED","dept_name":"Rural Water Supply Department (Panchayat Raj and Rural Development)","title":"Outcome Budget 2026-27 (Volume VII/1): Rural Water Supply Department","year":"2026-27","doc_type":"Outcome Budget","url":APOB,"status":"official","checked":C,"local":"docs/AP/outcome_budget_2026_27.pdf","sha256":sha256(B+"reports/docs/AP/outcome_budget_2026_27.pdf"),
  "figures":[F("budget estimate, department total",507934.64,"Rs lakh","2026-27",266,"Total 5079,34.64"),
   F("budget estimate, Jal Jeevan Mission",400000.00,"Rs lakh","2026-27",265,"JAL JEEVAN MISSION (JJM)/NRDWM [AP172] 4000,00.00"),
   F("target: functional household tap connections",16,"lakh connections (target)","2026-27",265,"Functional household tap connections Lakh Numbers 16")]}]
D["TN"]=[
 {"dept":"PWD","dept_name":"Highways and Minor Ports Department","title":"Highways and Minor Ports Department Policy Note 2024-2025 (Demand No. 21)","year":"2024-25","doc_type":"Demand for Grants notes","url":"https://ckicp.tn.gov.in/admin/uploads/fnews_pdf27.pdf","status":"official","checked":C,"local":"docs/TN/highways_pn_2024_25.pdf","sha256":sha256(B+"reports/docs/TN/highways_pn_2024_25.pdf"),
  "figures":[F("state road network (SH, MDR, ODR) under state government",67216,"km","2024",8,"Other District Roads (ODR) of 67216 km length are under the control of the State Government"),
   F("roads widened/improved in last three years",7966.11,"km","2021-22 to 2023-24",37,"widening/ improvements of 7966.11 km length of roads and construction of 1841 bridges / culverts at a cost of Rs.14,980.65 Cr"),
   F("cost of widening/improvement works completed in last three years",14980.65,"Rs crore","2021-22 to 2023-24",37,"at a cost of Rs.14,980.65 Cr"),
   F("Panchayat roads upgraded as ODR",4104.82,"km","2021-22 to 2023-24",69,"from 2021-22 to 2023-24, 4104.82 km length of 1823 Panchayat Union Roads / Panchayat Roads have been upgraded as ODR at a total cost of Rs.3856.95 Cr")]}]
notes={"AP":"Outcome Budget figures are budget estimates and annual physical targets, not achievements. Page numbers are PDF page numbers (printed page numbers are 10 lower). Outcome Budget 2025-26 (Vol VII/1) also on apfinance.gov.in, not parsed.",
"TN":"Policy note hosted on the CKICP (Tamil Nadu govt) site; 2023-24 note URL on tnhighways.tn.gov.in returned 404. RDPR, MAWS and TWAD policy notes not collected (time).",
"KA":"Not collected: Karnataka Outcome Budget / department annual reports not located on finance.karnataka.gov.in within time budget.",
"KL":"Not collected: no PWD or LSGD annual administration report found on official Kerala sites within time budget. Kerala Economic Review (spb.kerala.gov.in) is a candidate.",
"TS":"Not collected: no Telangana department annual report or outcome budget located within time budget.",
"PY":"Not collected: no Puducherry department annual report located within time budget.",
"GA":"Not collected: no Goa department annual report located within time budget.",
"MH":"Not collected: Maharashtra department annual reports / performance budgets not located within time budget (BEAMS is the budget portal)."}
blocked={"TN":["tnhighways.tn.gov.in Policy Note 2023-24 PDF: 404"]}
for k in ["KA","TN","KL","AP","TS","PY","GA","MH"]:
    st,nm=ST[k]
    o={"st":st,"st_name":nm,"ST":k,"as_of":C,"reports":D.get(k,[]),"notes":notes[k],"blocked":blocked.get(k,[])}
    s=json.dumps(o,ensure_ascii=False,indent=1); assert "—" not in s and "–" not in s
    open(B+f"reports/annual_{k}.json","w").write(s); print(k,len(o["reports"]),sum(len(r["figures"]) for r in o["reports"]))
