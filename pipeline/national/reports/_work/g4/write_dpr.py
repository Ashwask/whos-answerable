import json, sys
sys.path.insert(0,'reports_scripts')
from states import ST
from net import sha256
D="2026-12-12"
def R(title,project,scheme,dt,cost_rs,cost_text,agency,year,url,city=None,local=None,note=None):
    r={"title":title,"project":project,"scheme":scheme,"doc_type":dt,"cost_rs":cost_rs,"cost_text":cost_text,"agency":agency}
    if city: r["city"]=city
    r.update({"year":year,"url":url,"status":"official","checked":D})
    if local: r["local"]=local; r["sha256"]=sha256("reports/"+local)
    if note: r["note"]=note
    return r
WB="World Bank projects API (search.worldbank.org/api/v2/projects) field totalamt = World Bank commitment, not total project cost."
P={
"UP":[R("Cabinet approves Kanpur Metro Rail Project (PIB, 28 Feb 2019)","Kanpur Metro Rail Project (IIT to Naubasta 23.785 km; Agriculture University to Barra-8 8.60 km)","Metro","project page",110764800000,"Rs 11,076.48 crore (estimated cost)","Uttar Pradesh Metro Rail Corporation / MoHUA","2019","https://pib.gov.in/PressReleasePage.aspx?PRID=1566737","Kanpur",note="Quote: 'Estimated cost of the project is Rs. 11,076.48 Cr. and project will be completed in 5 years.'"),
      R("Cabinet approves Agra Metro Rail Project (PIB, 28 Feb 2019)","Agra Metro Rail Project (Sikandra to Taj East Gate 14.00 km; Agra Cantt to Kalindi Vihar 15.40 km)","Metro","project page",83796200000,"Rs 8,379.62 crore (estimated cost)","Uttar Pradesh Metro Rail Corporation / MoHUA","2019","https://pib.gov.in/PressReleasePage.aspx?PRID=1566739","Agra",note="Quote: 'Estimated cost of the project is Rs. 8,379.62Cr. and project will be completed in 5 years'"),
      R("Uttar Pradesh Core Road Network Development Project (World Bank P147864)","UP Core Road Network Development","State road","project page",None,"World Bank commitment USD 400 million (approved 2019-03-29, closed)","PWD Uttar Pradesh / World Bank","2019","https://projects.worldbank.org/en/projects-operations/project-detail/P147864",note=WB)],
"BR":[R("Boost to Public Transport and Connectivity in Patna (PIB, 13 Feb 2019)","Patna Metro Rail Project (Danapur to Mithapur 16.94 km; Patna Railway Station to New ISBT)","Metro","project page",133657700000,"Rs 13,365.77 crore (estimated cost)","Patna Metro Rail Corporation / MoHUA","2019","https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=1564350","Patna",note="Quote: 'at an estimated cost of Rs.13365.77 crore. Project Details: The Project will be completed in five years.'")],
"JH":[R("Jharkhand Municipal Development Project (World Bank P158502)","Jharkhand Municipal Development Project","Other","project page",None,"World Bank commitment USD 147 million (approved 2018-12-12)","Urban Development and Housing Department, Jharkhand / World Bank","2018","https://projects.worldbank.org/en/projects-operations/project-detail/P158502",note=WB)],
"OD":[R("State Annual Action Plan (SAAP) FY 2017-18, AMRUT, Odisha","AMRUT SAAP 2017-18 (9 AMRUT ULBs)","AMRUT","project report",6072600000,"Rs 607.26 crore (total planned SAAP expenditure; central assistance Rs 303.63 crore)","Housing and Urban Development Department, Odisha","2017","https://urban.odisha.gov.in/sites/default/files/2023-11/SAAP_%202017-18.pdf",local="docs/OD/amrut_saap_2017_18.pdf",note="PDF p.60: 'The SAAP 2017-18 proposes the projects worth INR 607.26 crore.'")],
"WB":[R("West Bengal Inland Water Transport, Logistics and Spatial Development Project (World Bank P166020)","WB Inland Water Transport, Logistics and Spatial Development","Other","project page",None,"World Bank commitment USD 105 million (approved 2020-11-30)","Transport Department, West Bengal / World Bank","2020","https://projects.worldbank.org/en/projects-operations/project-detail/P166020",note=WB)],
"UK":[R("ADB RRP: Uttarakhand Integrated and Resilient Urban Development Project (38272-044)","Uttarakhand Integrated and Resilient Urban Development Project","State water","project report",None,"USD 156.25 million (estimated project cost)","Urban Development Department, Uttarakhand / ADB","2021","https://www.adb.org/sites/default/files/project-documents/38272/38272-044-rrp-en.pdf",local="docs/UK/adb_38272_044_rrp.pdf",note="PDF p.12: 'The project is estimated to cost $156.25 million (Table 1).'"),
      R("ADB RRP: Uttarakhand Livability Improvement Project (56304-001)","Uttarakhand Livability Improvement Project","State water","project report",None,"USD 274.9 million (estimated project cost)","Urban Development Department / UUSDA, Uttarakhand / ADB","2024","https://www.adb.org/sites/default/files/project-documents/56304/56304-001-rrp-en.pdf",local="docs/UK/adb_56304_001_rrp.pdf",note="PDF p.13: 'The project is estimated to cost $274.9 million (Table 1).'"),
      R("Uttarakhand Water Supply Program for Peri Urban Areas (World Bank P158146)","Uttarakhand Water Supply Program for Peri Urban Areas","State water","project page",None,"World Bank commitment USD 120 million (approved 2018-01-04)","Government of Uttarakhand / World Bank","2018","https://projects.worldbank.org/en/projects-operations/project-detail/P158146",note=WB)],
"HP":[R("Shimla-Himachal Pradesh Water Supply and Sewerage Services Improvement Program (World Bank P174732)","Shimla WSS Improvement Program (PforR)","State water","project page",None,"World Bank commitment USD 160 million (approved 2021-11-05)","Shimla Jal Prabandhan Nigam Limited / World Bank","2021","https://projects.worldbank.org/en/projects-operations/project-detail/P174732","Shimla",note=WB)],
"PB":[R("Punjab Municipal Services Improvement Project (World Bank P170811)","Punjab Municipal Services Improvement Project","State water","project page",None,"World Bank commitment USD 105 million (approved 2021-03-31)","Local Government Department, Punjab / World Bank","2021","https://projects.worldbank.org/en/projects-operations/project-detail/P170811",note=WB)],
"HR":[R("Cabinet approves Metro Connectivity from HUDA City Centre to Cyber City, Gurugram (PIB, 7 Jun 2023)","Gurugram Metro: HUDA City Centre to Cyber City with spur to Dwarka Expressway (28.50 km, 27 stations)","Metro","project page",54520000000,"Rs 5,452 crore (total completion cost)","Haryana Mass Rapid Transport Corporation / MoHUA","2023","https://pib.gov.in/PressReleasePage.aspx?PRID=1930452","Gurugram",note="Quote: 'The total completion cost of the project will be Rs.5,452 crore.'")],
}
for k,v in P.items():
    code,name=ST[k]
    out={"st":code,"st_name":name,"ST":k,"as_of":D,"projects":v,
         "notes":"Below the 3 to 10 target for several states owing to time. PIB Cabinet releases used as official project pages for metro costs; World Bank / ADB documents are openly published. No Smart City SPV DPRs located in the time available.",
         "blocked":[]}
    s=json.dumps(out,ensure_ascii=False,indent=1); assert "—" not in s and "–" not in s
    open(f"reports/dpr_{k}.json","w").write(s); print(k,len(v))
