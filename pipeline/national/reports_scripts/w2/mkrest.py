import json,sys,hashlib
sys.path.insert(0,'..'); from states import ST
C="2026-12-12"; B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports/'
def sha(f): return hashlib.sha256(open(B+f,'rb').read()).hexdigest()
def pib(i): return f"https://www.pib.gov.in/PressReleasePage.aspx?PRID={i}"
def J(title,project,scheme,cost_cr,cost_text,agency,city,year,url,doc_type="project page"):
    return dict(title=title,project=project,scheme=scheme,doc_type=doc_type,cost_rs=(round(cost_cr*1e7) if cost_cr is not None else None),cost_text=cost_text,agency=agency,city=city,year=year,url=url,status="official",checked=C)
PIBN="Cost read from official PIB release (Government of India); DPR PDFs themselves not located on official sites in this pass."
dpr={
'GJ':([J("Cabinet approves Ahmedabad Metro Rail Project Phase II","Ahmedabad Metro Phase II (Motera to Mahatma Mandir, GNLU to GIFT City, 28.254 km)","Metro",5384.17,"Rs 5384.17 crore (total completion cost)","Gujarat Metro Rail Corporation (GMRC)","Ahmedabad","2019",pib(1565322)),
 J("Surat Metro Rail Project approved by Government of India","Surat Metro (two corridors, 40.35 km)","Metro",12020.32,"Rs 12020.32 crore (estimated)","Gujarat Metro Rail Corporation (GMRC)","Surat","2019",pib(1568451)),
 J("Cabinet approves Ahmedabad Metro Rail project Phase 2A (Koteshwar Road to Airport corridor)","Ahmedabad Metro Phase 2A","Metro",2169.04,"Rs 2,169.04 crore (completion cost incl. IDC)","Gujarat Metro Rail Corporation (GMRC)","Ahmedabad","2026",pib(2271058))],PIBN),
'RJ':([J("Cabinet approves Jaipur Metro Project Phase-2","Jaipur Metro Phase-2 (Prahladpura to Todi Mod, 41 km, 36 stations)","Metro",13037.66,"Rs 13,037.66 crore (total project cost)","Rajasthan Metro Rail Corporation Ltd","Jaipur","2026",pib(2250040)),
 J("Output-Outcome Budget 2026-27: PWD Rajasthan State Highways Development Project (RSHA) I, ADB","Rajasthan State Highways Development Project I (ADB)","State road",None,"Rs 477.45 crore (2026-27 outlay, not project cost); 2024-25 achievement Rs 978.31 crore, 85 km (printed page 198)","Rajasthan State Highway Authority / PWD","","2026","https://finance.rajasthan.gov.in/docs/budget/statebudget/2026-2027/OUTPUT-OUTCOME-BUDGET-2026-27.pdf","project report")],PIBN+" RSHA entry is a budget outlay line, not total project cost."),
'MP':([J("Cabinet approves Bhopal Metro Rail Project","Bhopal Metro (Karond Circle to AIIMS, Bhadbhada Square to Ratnagiri Tiraha, 27.87 km)","Metro",6941.40,"Rs 6941.40 crore (estimated)","Madhya Pradesh Metro Rail Co Ltd","Bhopal","2018",pib(1548397)),
 J("Boost to Metro Rail connectivity in Indore","Indore Metro Ring Line (31.55 km)","Metro",7500.80,"Rs 7500.80 crore (estimated)","Madhya Pradesh Metro Rail Co Ltd","Indore","2018","https://www.pib.gov.in/newsite/PrintRelease.aspx?relid=183935")],PIBN),
'CG':([J("NHAI commences construction of Rs 3,147 crore project in Chhattisgarh (Pathalgaon-Kunkuri to CG/Jharkhand border, NH-43)","NH-43 Pathalgaon-Kunkuri to Chhattisgarh/Jharkhand border, Raipur-Dhanbad Economic Corridor","Other",3147,"Rs 3,147 crore (total investment)","National Highways Authority of India","Jashpur","2026",pib(2254605))],"Only one verified project. National highway (NHAI), listed as major road in the state. "+PIBN),
'DL':([J("Cabinet approves Delhi Metro's Phase-4 project (three priority corridors)","Delhi Metro Phase IV priority corridors (61.679 km)","Metro",24948.65,"Rs 24,948.65 crore (total completion cost)","Delhi Metro Rail Corporation","Delhi","2019","https://www.pib.gov.in/newsite/PrintRelease.aspx?relid=189270"),
 J("Cabinet approves two corridors of Delhi Metro Phase-IV: Lajpat Nagar to Saket G-Block and Inderlok to Indraprastha","Delhi Metro Phase IV two corridors (20.762 km)","Metro",8399,"Rs 8,399 crore (total project cost)","Delhi Metro Rail Corporation","Delhi","2024",pib(2014128)),
 J("Cabinet approves Rithala-Kundli corridor of Delhi Metro Phase-IV project","Rithala to Kundli corridor (26.463 km)","Metro",6230,"Rs 6,230 crore (completion cost)","Delhi Metro Rail Corporation","Delhi","2024",pib(2081693))],PIBN),
'CH':([J("Implementation of ICCC","Integrated Command and Control Centre","Smart Cities Mission",294.94,"Rs 294.94 Cr (Capex 240.8 Cr, Opex 54.10 Cr); completed 27.03.2022","Chandigarh Smart City Ltd (implementing agency: Bharat Electronics Ltd)","Chandigarh","2022","https://chandigarhsmartcity.in/implementation-of-iccc"),
 J("Smart Street Light","Smart street lighting monitoring","Smart Cities Mission",3.01,"Rs 3.01 Cr; completed 20.11.2023","Chandigarh Smart City Ltd","Chandigarh","2023","https://chandigarhsmartcity.in/smart-street-light"),
 J("Union Home Minister inaugurates 24x7 Water Supply Project at Manimajra under Smart City Mission","Manimajra 24x7 water supply","Smart Cities Mission",None,"about Rs 75 crore (approximate, as stated)","Chandigarh Smart City Ltd / MC Chandigarh","Chandigarh","2024",pib(2041307))],"Smart City SPV project pages and PIB."),
'JK':([J("PM inaugurates and lays foundation stone for projects worth over Rs 32,000 crore in Jammu and Kashmir (includes Srinagar Ring Road phase two)","Srinagar Ring Road phase two: four-laning of Sumbal to Wayul NH-1 (24.7 km)","Other",None,None,"Government of India (MoRTH)","Srinagar","2024",pib(2007344))],"Only one verified item; cost for the individual project not stated in release (Rs 32,000 crore is the multi-sector package). JK Smart City SPV sites unreachable (jammusmartcity.in 525)."),
'LA':([],"No project document verified in this pass (web search quota exhausted mid-task). Candidates to check: Shinku La tunnel (Nimu-Padum-Darcha), Green Energy Corridor Phase II Ladakh, Leh Smart/AMRUT works."),
'DN':([J("PM lays foundation stone and dedicates development projects worth more than Rs 4850 crores in Silvassa","Package of 96 projects (schools, Government Engineering College Daman, roads, fish market, water supply augmentation)","Other",None,"more than Rs 4850 crores (96-project package)","UT Administration of DNH and DD","Silvassa","2023",pib(1919552)),
 J("PM inaugurates and lays foundation stone of development projects worth around Rs 2,970 crore in Daman","Package of projects (healthcare, aviation, tourism, infrastructure)","Other",None,"around Rs 2,970 crore (package)","UT Administration of DNH and DD","Daman","2026",pib(2269634))],"Only multi-project packages verified; cost_rs left null because figures are package totals stated as 'more than' / 'around'."),
}
RJURL="https://finance.rajasthan.gov.in/docs/budget/statebudget/2026-2027/OUTPUT-OUTCOME-BUDGET-2026-27.pdf"
RJL="docs/RJ/outcome_budget_2026_27.pdf"; DLURL="https://delhiplanning.delhi.gov.in/sites/default/files/Planning/important-news/outcome_budget_2023-24_1-9-23.pdf"; DLL="docs/DL/outcome_budget_2023_24.pdf"
def F(m,v,u,per,pg,q): return dict(metric=m,value=v,unit=u,period=per,page=pg,quote=q)
def R(dept,dn,title,year,url,loc,figs,dt):
    return dict(dept=dept,dept_name=dn,title=title,year=year,url=url,status="official",checked=C,doc_type=dt,local=loc,sha256=sha(loc),figures=figs)
ann={
'RJ':([R("PWD","Public Works Department, Rajasthan","Output-Outcome Budget 2026-27 (PWD chapter)","2026-27",RJURL,RJL,[
  F("State Highways and MDR (State Road Fund) expenditure",626.65,"Rs crore","2024-25",198,"State Highways and Major District Roads-Sate Road Fund(SRF) 626.65 1. 1359 (Kms)"),
  F("State Highways and MDR (State Road Fund) length",1359,"km","2024-25",198,"626.65 1. 1359 (Kms)"),
  F("SM&R State Highways / District Roads expenditure",1007.50,"Rs crore","2024-25",198,"Strenthing, Modernization and Renovation(SM&R) 1007.50 1. 909 (Kms)"),
  F("SM&R road length",909,"km","2024-25",198,"1007.50 1. 909 (Kms)"),
  F("Central Road Infrastructure Fund expenditure",1313.59,"Rs crore","2024-25",198,"Central Road Infrastructure Fund (CRIF) 1313.59 1. 1116 (Kms)"),
  F("Rural Roads expenditure",4132.09,"Rs crore","2024-25",199,"Rural Roads 4132.09 1. 5866 (Kms)"),
  F("Rural Roads length",5866,"km","2024-25",199,"Rural Roads 4132.09 1. 5866 (Kms)"),
  F("Rural Roads 2026-27 outlay",5000,"Rs crore","2026-27",199,"Rural Roads 4132.09 1. 5866 5000.00 0.00 5000.00")],"Output-Outcome Budget"),
 R("PHED","Public Health Engineering Department, Rajasthan","Output-Outcome Budget 2026-27 (PHED chapter)","2026-27",RJURL,RJL,[
  F("Rural water supply (other than JJM) expenditure",838.67,"Rs crore","2024-25",216,"Rural water supply of the state other than jal jeevan 838.67"),
  F("Pipeline laid under rural water supply (other than JJM)",1800,"km","2024-25",216,"Total 1800 Kms of Pipeline laid (all types inclusive)"),
  F("Rural water supply (other than JJM) 2026-27 outlay",1217.63,"Rs crore","2026-27",216,"838.67 1. Total 1000 Nos. of Pumps installed 1217.63")],"Output-Outcome Budget"),
 R("UDD","Local Self Government Department, Rajasthan","Output-Outcome Budget 2026-27 (LSG chapter)","2026-27",RJURL,RJL,[
  F("PMAY-Urban expenditure",395.32,"Rs crore","2024-25",243,"PRADHAN MANTRY AWAS YOJNA-Urban 395.32"),
  F("PMAY-Urban houses completed",39503,"houses","2024-25",243,"Construction of 39503 Houses completed"),
  F("Swachh Bharat Mission (Urban) expenditure",122.785,"Rs crore","2024-25",243,"SWACHH BHARAT MISSION 122.785")],"Output-Outcome Budget")],
 "Rajasthan Output-Outcome Budget 2026-27 (Planning (Evaluation) Dept) gives 2024-25 achievements and 2026-27 targets per scheme. Page = printed page number in the document (PDF page is about 15 higher). No separate department annual reports fetched. Rural Development / Panchayati Raj chapters (printed pages 228 to 242) not extracted."),
'DL':([R("PHED","Delhi Jal Board","Outcome Budget 2023-24, GNCTD (Delhi Jal Board chapter)","2023-24",DLURL,DLL,[
  F("Average water production",995,"MGD","2022-23",137,"Average water production (in MGD) 929.13 995 1025"),
  F("Non revenue water",58.28,"percent","2022-23",137,"% of water lost (Non revenue water) 51.1 58.28 50"),
  F("Total revenue collection",1703.99,"Rs crore","2022-23",137,"Total Revenue Collection (in Cr/annum) 1,530.60 1703.99 2000"),
  F("Water network length",15007,"km","2023-24",136,"930 MGD of potable water is supplied through the 15007 KM water network")],"Outcome Budget"),
 R("PWD","Public Works Department, GNCTD","Outcome Budget 2023-24, GNCTD (PWD chapter)","2023-24",DLURL,DLL,[
  F("Road length strengthened",582.73,"km","2022-23",159,"Total length of road to be strengthened during the year (in KM) 257.5 582.73 438.99"),
  F("Road stretches strengthened",481,"stretches","2022-23",159,"Number of road stretches strengthened 162 481 262"),
  F("Total PWD road length in Delhi",1356,"km","2023-24",159,"Total length of PWD roads in Delhi is 1356 Km")],"Outcome Budget")],
 "Only the 2023-24 Outcome Budget was fetched (actuals 2021-22 and 2022-23). Later editions (2024-25 onward) not located in this pass. Page = printed page number."),
}
for k in ['GJ','RJ','MP','CG','DL','CH','JK','LA','DN']:
    st,nm=ST[k]; h={"st":st,"st_name":nm,"ST":k,"as_of":C}
    pr,n=dpr[k]; o=dict(h,projects=pr,notes=n,blocked=[]); s=json.dumps(o,ensure_ascii=False); assert '—' not in s and '–' not in s
    open(B+f'dpr_{k}.json','w').write(s)
    if k in ann: rp,n2=ann[k]
    else: rp,n2=[],"No department annual report, outcome budget or performance budget fetched in this pass (time and web search quota exhausted). Finance sites: "+{'GJ':"financedepartment.gujarat.gov.in budget pages list budget docs but no outcome budget located",'MP':"finance.mp.gov.in returned 403",'CG':"finance.cg.gov.in budget section returned 403",'CH':"chandigarh.gov.in not explored",'JK':"jakfinance.jk.gov.in not explored for budget volumes",'LA':"ladakh.gov.in not explored",'DN':"ddd.gov.in not explored"}[k]+"."
    bl={'MP':["finance.mp.gov.in: HTTP 403","mppwd.gov.in: HTTP 403"],'CG':["finance.cg.gov.in/budget: HTTP 403"]}.get(k,[])
    o=dict(h,reports=rp,notes=n2,blocked=bl); s=json.dumps(o,ensure_ascii=False); assert '—' not in s and '–' not in s
    open(B+f'annual_{k}.json','w').write(s)
    print(k,'dpr',len(pr),'annual',len(rp),'figs',sum(len(r['figures']) for r in rp))
