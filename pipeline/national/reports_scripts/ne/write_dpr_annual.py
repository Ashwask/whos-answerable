import json, sys
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports_scripts'
sys.path.insert(0,B)
from states import ST
import net
OUT='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports/'
C="2026-12-12"
API="https://search.worldbank.org/api/v2/projects?format=json&id={}&fl=lendprojectcost,totalcommamt"
def WB(pid,title,agency,year,cost_m,commit_m,scheme="Other",city=None):
    d=dict(title=title,project=title,scheme=scheme,doc_type="project page",cost_rs=None,
      cost_text=f"USD {cost_m} million total project cost; World Bank commitment USD {commit_m} million (World Bank Projects API fields lendprojectcost, totalcommamt)",
      agency=agency,year=year,url=f"https://projects.worldbank.org/en/projects-operations/project-detail/{pid}",cost_source=API.format(pid),status="official",checked=C)
    if city: d["city"]=city
    return d
def R(**k):
    k.setdefault("status","official"); k.setdefault("checked",C); k.setdefault("doc_type","project page"); return k
D={
"AS":[WB("P178581","Assam Resilient Rural Bridges Program","Public Works Roads Department, Government of Assam","2024","587.06","452"),
 WB("P157929","Assam Inland Water Transport Project","Transport Department, Government of Assam","2019","110","88"),
 WB("P174593","Assam Integrated River Basin Management Program","Flood and River Erosion Management Agency of Assam; Water Resources Department, Assam","2023","135","108"),
 R(title="Assam State Roads Project (World Bank assisted)",project="Improvement of State Highways and Major District Roads",scheme="State road",doc_type="project page",cost_rs=None,
   cost_text="US$ 400 million total project cost, incl. US$ 320 million World Bank loan and US$ 80 million state share (as stated on PWRD page)",agency="PWRD through Assam State Road Board",year="2012",
   url="https://pwdroads.assam.gov.in/scheme-page/assam-state-roads-project",related="https://pwdroads.assam.gov.in/sites/default/files/public_utility/ASRP%20PAD.pdf")],
"ML":[WB("P168097","Meghalaya Integrated Transport Project","Meghalaya Infrastructure Development Finance Corporation","2020","150","120",scheme="State road")],
"MZ":[WB("P145778","Mizoram State Roads II: Regional Transport Connectivity Project","Public Works Department of Mizoram","2014","107","107",scheme="State road"),
 R(title="AMRUT 2.0 Mizoram state allocation (23 census towns)",project="AMRUT 2.0 Mizoram",scheme="AMRUT 2.0",cost_rs=1577800000,cost_text="Rs 157.78 crore total allocation incl. Rs 15.78 crore state share; Rs 143 crore central assistance (UD&PA page)",
   agency="UD&PA Department, Mizoram",year="2022",url="https://udpa.mizoram.gov.in/page/atal-mission-for-rejuvenation-and-urban-transformation-20-amrut-20")],
"NL":[R(title="Water supply to Mon village and four surrounding villages, Mon district (NLCPR)",project="Mon water supply",scheme="State water",cost_rs=154667000,cost_text="Rs 1546.67 lakh estimated cost, sanctioned 2015-16 by Ministry of DoNER",agency="PHED Nagaland",city="Mon",year="2015-16",url="https://phed.nagaland.gov.in/2021/10/05/projects-funded-by-other-ministries-agencies/"),
 R(title="Water supply to Samzuiram village, Peren district (NLCPR)",project="Samzuiram water supply",scheme="State water",cost_rs=189316000,cost_text="Rs 1893.16 lakh estimated cost, sanctioned 2017-18",agency="PHED Nagaland",year="2017-18",url="https://phed.nagaland.gov.in/2021/10/05/projects-funded-by-other-ministries-agencies/"),
 R(title="Gravity water supply to Aboi HQ and Longching EAC HQ, Mon district (NLCPR)",project="Aboi and Longching water supply",scheme="State water",cost_rs=96598000,cost_text="Rs 965.98 lakh estimated cost, sanctioned 2017-18",agency="PHED Nagaland",year="2017-18",url="https://phed.nagaland.gov.in/2021/10/05/projects-funded-by-other-ministries-agencies/"),
 R(title="Augmentation of water supply, Japukong Range, 5 villages, Mokokchung district (NEC)",project="Japukong Range water supply",scheme="State water",cost_rs=48474000,cost_text="Rs 484.74 lakh estimated cost, sanctioned 2013-14",agency="PHED Nagaland",year="2013-14",url="https://phed.nagaland.gov.in/2021/10/05/projects-funded-by-other-ministries-agencies/")],
"TR":[WB("P178418","Tripura Rural Economic Growth and Service Delivery Project","Department of Tribal Welfare, Government of Tripura","2023","175","140")],
"AN":[R(title="Improvement, widening, footpath and cycle track from Govind Nagar junction to Dolphin Yatri Niwas (2050 m)",project="Govind Nagar to Dolphin Yatri Niwas road",scheme="State road",doc_type="project page",cost_rs=73511628,cost_text="Agreement amount Rs 7,35,11,628 (Agt No 70 of 13-14)",agency="Andaman Public Works Department",year="2013-14",url="https://apwd.and.nic.in/APWD/ProjectsInProgress.htm",note="Listed under APWD 'Major Projects in Progress'; page appears not updated since about 2014"),
 R(title="Improvement of road Subhasgram to Hathilevel Ph-I (13 to 18 km), Diglipur",project="Subhasgram to Hathilevel road",scheme="State road",cost_rs=39128522,cost_text="Agreement amount Rs 3,91,28,522 (Agt No 37/13-14)",agency="Andaman Public Works Department",year="2013-14",url="https://apwd.and.nic.in/APWD/ProjectsInProgress.htm")],
}
DN={"AS":"World Bank project pages: costs from World Bank Projects API (USD, not converted). Guwahati Smart City SPV site lists only tenders, no project cost list found.",
"AR":"No official DPR or project cost page found within time budget; Itanagar Smart City domain now unrelated.","MN":"PWD Manipur 'Projects' page is an empty template; no official DPR found within time budget.",
"ML":"megurban.gov.in lists old master plans/DPR titles without costs.","MZ":"","NL":"PHED page dated 5 Oct 2021.","SK":"No official infra DPR/project cost page found within time budget.",
"TR":"World Bank rural project only; Agartala Smart City SPV site not found.","AN":"","LD":"No official DPR or project cost page found within time budget."}
TRDOC=dict(local="docs/TR/outcome_budget_2025_26.pdf",sha256=net.sha256(OUT+"docs/TR/outcome_budget_2025_26.pdf"))
TRU="https://finance.tripura.gov.in/sites/default/files/Output%20%26%20Outcome%20Budget%202025-26.pdf"
def TRR(dept,dname,figs): 
    d=dict(dept=dept,dept_name=dname,title="Output and Outcome Budget 2025-26",doc_type="Outcome Budget",year="2025-26",url=TRU,status="official",checked=C,figures=figs); d.update(TRDOC); return d
F=lambda m,v,u,p,q: dict(metric=m,value=v,unit=u,period="2025-26",page=p,quote=q)
A={"TR":[TRR("PWD","Public Works Department (R&B)",[F("PMGSY budget provision",300.00,"Rs crore",5,"PMGSY CSS 300.00"),F("PMGSY village roads target",430,"km",5,"Construction of village Roads(in Km) 430.00"),
   F("Road Development Works (state scheme) provision",520.00,"Rs crore",5,"Road Development State Scheme 520.00"),F("Road maintenance, improvement, strengthening target",1750,"km",5,"upgradation & strengthening 1750.00"),
   F("Central Road Fund provision",138.84,"Rs crore",5,"Cental Road Fund (CRF) CSS 138.84"),F("CRF roads target",59,"km",5,"Construction of Roads(in KM) 59.00")]),
 TRR("PHED","Public Works Department (Drinking Water and Sanitation)",[F("Solarization of small bore deep tube wells (SASCI) provision",105.00,"Rs crore",12,"105.00"),F("Small bore deep tube wells to be solarized",5000,"nos",12,"5,000 Nos.")]),
 TRR("RD","Rural Development Department",[F("NABARD RIDF rural infrastructure provision",35.46,"Rs crore",16,"NABARD rural 35.46"),F("RCC foot bridges (NABARD)",56,"nos",16,"Const. of RCC foot bridges. 56 Nos."),F("Cement concrete roads (NABARD)",69,"nos",16,"Const. of Cement Concrete Roads. 69 Nos.")]),
 TRR("UDD","Urban Development Department",[F("PMAY-Urban provision",150.00,"Rs crore",18,"PMAY-Urban CSS 150.00"),F("PMAY-Urban houses target",7000,"houses",18,"7,000 Nos."),F("AMRUT 2.0 provision",65.00,"Rs crore",18,"UT 2.0 CSS 65.00"),
   F("AMRUT 2.0 household tap connections target",21209,"connections",18,"21,209 Nos."),F("AMRUT 2.0 pipeline laying target",124.43,"km",18,"Lying of pipe line (in Km) 124.43 km")])]}

MD=OUT+"docs/MN/"
def MNR(y,path,url,figs): return dict(dept="UDD",dept_name="Municipal Administration, Housing and Urban Development Department, Manipur",title=f"Annual Administrative Report {y}",year=y,url=url,status="official",checked=C,local="docs/MN/"+path,sha256=net.sha256(MD+path),figures=figs)
U25="https://mahud.mn.gov.in/wp-content/uploads/2026/03/Annual-Administrative-Report-2025-26.pdf"
U23="https://mahud.mn.gov.in/wp-content/uploads/2025/05/Annual-Administrative-Report-2023-24.pdf"
G=lambda m,v,u,per,p,q: dict(metric=m,value=v,unit=u,period=per,page=p,quote=q)
A["MN"]=[MNR("2025-26","mahud_aar_2025-26.pdf",U25,[G("Imphal Smart City projects completed",21,"works","to date (2025-26 report)",5,"Till date 21 projects amounting to Rs. 344.01 Crore has been completed"),
  G("Imphal Smart City completed project value",344.01,"Rs crore","to date (2025-26 report)",5,"21 projects amounting to Rs. 344.01 Crore"),
  G("Imphal Smart City projects nearing completion value",171.67,"Rs crore","to date (2025-26 report)",5,"4 projects costing Rs. 171.67 Crore are nearing completion"),
  G("PMAY-U 1.0 funds released by Centre",546.30,"Rs crore","cumulative",7,"PMAY-U 1.0 Rs. 546.30 Crore"),
  G("PMAY-U 1.0 released to beneficiaries",521.00,"Rs crore","cumulative",7,"Rs. 521.00 Crore"),
  G("AMRUT 2.0 projects approved by MoHUA",195.92,"Rs crore","cumulative",12,"approved projects worth about Rs. 195.92 crore (CS + SS)")]),
 MNR("2023-24","mahud_aar_2023-24.pdf",U23,[G("Imphal Smart City projects completed",14,"works","to date (2023-24 report)",5,"Till date 14 projects amounting to Rs. 73.76 Crore has been completed"),
  G("Imphal Smart City completed project value",73.76,"Rs crore","to date (2023-24 report)",5,"Rs. 73.76 Crore has been completed"),
  G("PMAY-U BLC funds released by Centre",467.38,"Rs crore","cumulative",5,"467.38 Crore"),
  G("PMAY-U BLC released to beneficiaries",437.78,"Rs crore","cumulative",5,"437.78 Crore")])]
AN_MN="MAHUD Annual Administrative Reports 2025-26 and 2023-24 (2024-25 not listed on the page). Only urban department covered."
D["MN"]=[R(title="Imphal Smart City Mission projects (aggregate)",project="Imphal Smart City",scheme="Smart Cities Mission",doc_type="project report",cost_rs=None,cost_text="21 projects worth Rs 344.01 crore completed and 4 projects worth Rs 171.67 crore nearing completion (MAHUD Annual Administrative Report 2025-26, p.5)",agency="Imphal Smart City Ltd / MAHUD",city="Imphal",year="2026",url=U25,local="docs/MN/mahud_aar_2025-26.pdf",sha256=net.sha256(MD+"mahud_aar_2025-26.pdf")),
 R(title="AMRUT 2.0 Manipur approved projects (three tranches)",project="AMRUT 2.0 Manipur",scheme="AMRUT 2.0",doc_type="project report",cost_rs=1959200000,cost_text="about Rs 195.92 crore (CS + SS) approved by MoHUA; central share allocation Rs 170 crore (p.12)",agency="MAHUD Manipur",year="2026",url=U25,local="docs/MN/mahud_aar_2025-26.pdf",sha256=net.sha256(MD+"mahud_aar_2025-26.pdf"))]
DN["MN"]="Both entries drawn from MAHUD Annual Administrative Report 2025-26. PWD Manipur 'Projects' page is an empty template."

AN={k:"No department annual report or outcome budget located and verified within the time budget." for k in ST if k in DN}
AN["MN"]=AN_MN
AN["TR"]="Single document: Tripura Output and Outcome Budget 2025-26 (Finance Department); targets are budget-year targets, not achievements. 2026-27 Outcome Budget not seen on finance.tripura.gov.in listing."
for k in DN:
    st,name=ST[k]
    h={"st":st,"st_name":name,"ST":k,"as_of":C}
    for fn,key,val,note in (("dpr","projects",D.get(k,[]),DN[k]),("annual","reports",A.get(k,[]),AN[k])):
        o=dict(h); o[key]=val; o["notes"]=note; o["blocked"]=[]
        s=json.dumps(o,ensure_ascii=False,indent=1); assert "–" not in s and "—" not in s
        open(OUT+f"{fn}_{k}.json","w").write(s)
    print(k,len(D.get(k,[])),len(A.get(k,[])))
