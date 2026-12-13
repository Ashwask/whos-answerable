import json, sys
sys.path.insert(0,'/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports_scripts')
from states import ST
OUT='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports/'
C="2026-12-12"
IIPA="https://fincomindia.nic.in/asset/doc/commission-reports/16th-FC/studies/commission/Summaries%20of%20Latest%20SFC%20Reports%20by%20IIPA.pdf"
def P(name,url,owner,kind,pub,mr,fmt): return dict(name=name,url=url,owner=owner,kind=kind,publishes=pub,machine_readable=mr,formats=fmt,status="official",checked=C)
EP="procurement portal"; BF="budget/finance portal"; DP="department portal"
D={}
D["AS"]=dict(sfc=dict(name="Report of the Seventh Assam State Finance Commission (2026-31), Vol I to IV",number=7,year="2025",url="https://finance.assam.gov.in/information-and-services/7th-assam-state-finance-commission",status="official",checked=C,note="Report dated October 2025 (cover of Vol I); page links Vol I to IV PDFs and the ATR (e.g. https://finance.assam.gov.in/sites/default/files/swf1/dms3_vol-i.pdf). Sixth ASFC (2020-25) final report also on assambidhansabha.org."),
 portals=[P("Assam eProcurement System","https://assamtenders.gov.in/nicgep/app","Government of Assam (NIC GePNIC)",EP,"Live and archived tenders, awards of contract","partial",["HTML"]),
 P("Finance Department, Assam: budget documents","https://finance.assam.gov.in/document/assam-budget","Finance Department, Assam",BF,"Annual budget documents, budget speeches, SFC reports","no",["PDF"]),
 P("State Finance Commission, Assam","https://sfcassam.nic.in/","Assam State Finance Commission","budget/finance portal","SFC reports and local body finance information","no",["PDF","HTML"]),
 P("Public Works (Roads) Department","https://pwdroads.assam.gov.in","PWRD, Assam","works monitoring dashboard","Schemes (incl. Assam State Roads Project), reports, notifications","no",["PDF","HTML"]),
 P("Panchayat and Rural Development Department","https://pnrd.assam.gov.in","P&RD, Assam",DP,"Rural schemes, orders, reports","no",["PDF","HTML"]),
 P("Public Health Engineering Department","https://phe.assam.gov.in","PHED, Assam",DP,"Water supply schemes and projects","no",["PDF","HTML"]),
 P("Directorate of Municipal Administration","https://dma.assam.gov.in","Housing and Urban Affairs, Assam","urban dept MIS","ULB list, AMRUT and Assam Municipal Development Project pages","no",["PDF","HTML"]),
 P("Guwahati Smart City Limited","https://gscl.assam.gov.in","Guwahati Smart City Limited (SPV)",DP,"Smart City tenders and project notices","no",["PDF","HTML"]),
 P("Guwahati Metropolitan Development Authority","https://gmda.assam.gov.in","GMDA",DP,"Master plan, projects, notices","no",["PDF","HTML"]),
 P("Directorate of Economics and Statistics, Assam","https://des.assam.gov.in","DES, Assam","open data portal","Statistical handbooks and economic survey","partial",["PDF","HTML"]),
 P("Assam RTPS (Right to Public Services) portal","https://rtps.assam.gov.in","Government of Assam","grievance","Online public service delivery and application tracking","no",["HTML"])],
 notes="CM Dashboard (cmdashboard.assam.gov.in) is login-only, not listed. No state OGD instance found (assam.data.gov.in does not resolve).",
 blocked=["jjmassam.in: TLS certificate verification fails, not accessed"])
D["AR"]=dict(sfc=dict(name="Second Arunachal Pradesh State Finance Commission",number=2,year="2014",url=None,status="np",checked=C,note="Report not found online. Per IIPA summaries for the 16th Finance Commission (June 2025): constituted August 2012, report submitted June 2014, award 2015-16 to 2019-20, report not accepted by the state. Source: "+IIPA),
 portals=[P("Arunachal Pradesh eProcurement System","https://arunachaltenders.gov.in/nicgep/app","Government of Arunachal Pradesh (NIC GePNIC)",EP,"Live and archived tenders, award of contract","partial",["HTML"]),
 P("Department of Planning, Investment and Finance: Budget Estimates","https://arunachalplan.gov.in/budget-estimate-2/","Planning, Investment and Finance Department",BF,"Budget estimate documents","no",["PDF"]),
 P("Arunachal Budget portal","https://www.arunachalbudget.in/","Planning, Investment and Finance Department (linked from arunachalplan.gov.in)",BF,"State budget 2025-26 documents and highlights","no",["PDF","HTML"]),
 P("Arunachal Quality Monitoring (TPM/SQM)","https://arunachalbudget.in/monitoring/","Planning, Investment and Finance Department","works monitoring dashboard","Third party monitoring and state quality monitor system for works","partial",["HTML"]),
 P("Public Works Department, Eastern Zone","https://arunachalpwd.org","PWD Arunachal Pradesh",DP,"Zone works, tenders, notices","no",["HTML","PDF"]),
 P("PHE and Water Supply Department","https://phed.arunachal.gov.in","PHED Arunachal Pradesh",DP,"Water supply schemes and notices","no",["HTML","PDF"]),
 P("CM e-Jansunwai grievance system","https://cmejansunwai.arunachal.gov.in/","Government of Arunachal Pradesh","grievance","Public grievance lodging and tracking","no",["HTML"])],
 notes="itanagarsmartcity.in now resolves to an unrelated non-government news site, not listed. State GIS portal link (stategisportal.nic.in) on the state portal fails TLS verification.",
 blocked=["finance.arunachal.gov.in: connection timed out (3 tries)","pwd.arunachal.gov.in: timed out","stategisportal.nic.in: self-signed TLS certificate, not accessed"])
D["MN"]=dict(sfc=dict(name="Fourth Manipur State Finance Commission",number=4,year="2021",url="https://mahud.mn.gov.in/fourth-finance-commission/",status="np",checked=C,note="Full report not found online; MAHUD page describes the 4th SFC (2021 to 2026). Per IIPA summaries (June 2025): constituted October 2019, report July 2021, ATR March 2023. Source: "+IIPA),
 portals=[P("Manipur eProcurement System","https://manipurtenders.gov.in/nicgep/app","Government of Manipur (NIC GePNIC)",EP,"Live and archived tenders, award of contract","partial",["HTML"]),
 P("Manipur budget page (state portal)","https://manipur.gov.in/?page_id=31720","Finance Department, Manipur",BF,"Budget 2026-27 documents","no",["PDF"]),
 P("Public Works Department, Manipur","https://pwdmanipur.mn.gov.in/","PWD Manipur",DP,"Works, tenders, notices","no",["HTML","PDF"]),
 P("Public Health Engineering Department, Manipur","https://www.phedmanipur.gov.in/","PHED Manipur",DP,"Water supply schemes, notices","no",["HTML","PDF"]),
 P("Municipal Administration, Housing and Urban Development (MAHUD)","https://mahud.mn.gov.in","MAHUD, Manipur","urban dept MIS","Urban schemes, annual reports, SFC information, suo motu disclosure","no",["HTML","PDF"]),
 P("Imphal Municipal Corporation","http://imc.mn.gov.in/","Imphal Municipal Corporation",DP,"Municipal services and notices","no",["HTML"]),
 P("Planning Department, Manipur","https://planningmanipur.gov.in/","Planning Department, Manipur",BF,"Plan documents and schemes","no",["HTML","PDF"]),
 P("Directorate of Economics and Statistics, Manipur","https://des.mn.gov.in","DES Manipur","open data portal","Statistical publications","partial",["PDF"])],
 notes="imphalsmartcity.in no longer hosts the Smart City SPV (unrelated content), not listed.",
 blocked=["finance.mn.gov.in: connection reset by peer","rdmanipur.gov.in: timed out"])
D["ML"]=dict(sfc=dict(name="Meghalaya State Finance Commission",number=None,year=None,url=None,status="np",checked=C,note="No SFC report found online. The Meghalaya State Finance Commission Act, 2012 exists (India Code copy returned HTTP 504 on check). Meghalaya is largely a Sixth Schedule state; no Meghalaya entry in the IIPA summaries of latest SFC reports (June 2025)."),
 portals=[P("Meghalaya eProcurement System","https://meghalayatenders.gov.in/nicgep/app","Government of Meghalaya (NIC GePNIC)",EP,"Live and archived tenders, award of contract","partial",["HTML"]),
 P("Meghalaya Finance Department","https://megfinance.gov.in","Finance Department, Meghalaya",BF,"Budget speech, financial statement, disclosure statements, debt strategy","no",["PDF"]),
 P("Meghalaya Public Works Department","https://megpwd.gov.in","PWD Meghalaya",DP,"Roads and buildings works, tenders","no",["HTML","PDF"]),
 P("Public Health Engineering Department, Meghalaya","https://megphed.gov.in","PHED Meghalaya",DP,"Water supply schemes, notices","no",["HTML","PDF"]),
 P("Department of Urban Affairs, Meghalaya","https://megurban.gov.in","Urban Affairs Department",DP,"Urban schemes and notices","no",["HTML","PDF"]),
 P("Planning Department, Meghalaya","https://megplanning.gov.in","Planning Department, Meghalaya",BF,"Plan and outcome documents","no",["HTML","PDF"]),
 P("Meghalaya e-District Dashboard","https://meghalaya.gov.in/e-district","Government of Meghalaya","scheme MIS","e-District service delivery statistics","partial",["HTML"]),
 P("Meghalaya state portal tenders","https://meghalaya.gov.in/tenders","Government of Meghalaya",EP,"Tender notices from all departments","no",["HTML","PDF"])],
 notes="No state OGD instance found.",blocked=["megrti.gov.in: timed out"])
D["MZ"]=dict(sfc=dict(name="Report of the 2nd Mizoram State Finance Commission",number=2,year="2023",url="https://finance.mizoram.gov.in/uploads/attachments/2023/08/fbd78b801ab5de828b3d7f5852e4510e/report-of-2nd-sfc-of-mizoram.pdf",status="official",checked=C,note="Per IIPA summaries (June 2025): constituted April 2021, report July 2023, ATR August 2023, award 2021-22 to 2025-26."),
 portals=[P("Mizoram eProcurement System","https://mizoramtenders.gov.in/nicgep/app","Government of Mizoram (NIC GePNIC)",EP,"Live and archived tenders, award of contract","partial",["HTML"]),
 P("Finance Department, Mizoram: budget documents","https://finance.mizoram.gov.in/page/list-of-budget-documents","Finance Department, Mizoram",BF,"Budget documents by year","no",["PDF"]),
 P("Finance Commission Cell, Mizoram","https://finance.mizoram.gov.in/page/finance-commission-cell","Finance Department, Mizoram",BF,"SFC and Finance Commission documents by year","no",["PDF"]),
 P("Accounts and Treasuries, Mizoram","https://dat.mizoram.gov.in","Chief Controller of Accounts, Mizoram",BF,"Treasury and accounts information","no",["HTML","PDF"]),
 P("Public Works Department, Mizoram","https://pwd.mizoram.gov.in","PWD Mizoram",DP,"Works, tenders, notices","no",["HTML","PDF"]),
 P("Public Health Engineering Department, Mizoram","https://phed.mizoram.gov.in","PHED Mizoram",DP,"Water supply schemes, notices","no",["HTML","PDF"]),
 P("Urban Development and Poverty Alleviation, Mizoram","https://udpa.mizoram.gov.in","UD&PA Mizoram","urban dept MIS","Urban schemes, notices","no",["HTML","PDF"]),
 P("Rural Development Department, Mizoram","https://rd.mizoram.gov.in","RD Mizoram",DP,"Rural schemes, notices","no",["HTML","PDF"])],
 notes="aizawlsmartcity.mizoram.gov.in returns 404.",blocked=[])
D["NL"]=dict(sfc=dict(name="Third Nagaland State Finance Commission",number=3,year="2024",url=None,status="np",checked=C,note="Report not found online. Per IIPA summaries (June 2025): constituted March 2023, report February 2024, ATR February 2024, award 2023-24 to 2025-26. Source: "+IIPA),
 portals=[P("Nagaland eTendering System","https://nagalandtenders.gov.in/nicgep/app","Government of Nagaland (NIC GePNIC)",EP,"Live and archived tenders, award of contract","partial",["HTML"]),
 P("Department of Finance, Nagaland: budget","https://finance.nagaland.gov.in/subpage.aspx?Sel=3","Finance Department, Nagaland",BF,"Budget documents","no",["PDF"]),
 P("Nagaland Open Government Data page","https://nagaland.gov.in/ogd","Government of Nagaland","open data portal","OGD page on state portal","partial",["HTML"]),
 P("Nagaland state portal tenders","https://nagaland.gov.in/tenders","Government of Nagaland",EP,"Tender notices","no",["HTML","PDF"]),
 P("Public Health Engineering Department, Nagaland","https://phed.nagaland.gov.in","PHED Nagaland",DP,"Water supply schemes, notices","no",["HTML","PDF"])],
 notes="Could not locate working official sites for Nagaland PWD or Urban Development by direct check; state portal department directory is script-rendered.",
 blocked=["rd.nagaland.gov.in: TLS certificate verification fails"])
D["SK"]=dict(sfc=dict(name="Sixth Sikkim State Finance Commission",number=6,year="2024",url=None,status="np",checked=C,note="Report not found online. Per IIPA summaries (June 2025): constituted June 2022, report February 2024, ATR August 2024, award 2025-26 to 2029-30. Source: "+IIPA),
 portals=[P("Sikkim eProcurement System","https://sikkimtender.gov.in/nicgep/app","Government of Sikkim (NIC GePNIC)",EP,"Live and archived tenders, award of contract","partial",["HTML"]),
 P("Sikkim Open Government Data platform","https://sikkim.data.gov.in/","Government of Sikkim (OGD platform)","open data portal","State datasets","yes",["CSV","API"]),
 P("Finance Department, Sikkim","https://www.sikkim.gov.in/departments/finance-revenue-expenditure-department","Finance Department, Sikkim",BF,"Budget and finance documents","no",["PDF","HTML"]),
 P("Urban Development Department, Sikkim","https://www.sikkim.gov.in/departments/urban-dev-housing-department","UDD Sikkim","urban dept MIS","Urban schemes and notices","no",["HTML","PDF"]),
 P("Water Security and PHE Department, Sikkim","https://www.sikkim.gov.in/departments/water-security-phe-department","PHE Sikkim",DP,"Water supply schemes","no",["HTML","PDF"]),
 P("Rural Development Department, Sikkim","https://www.sikkim.gov.in/departments/rural-management-development-department","RDD Sikkim",DP,"Rural schemes","no",["HTML","PDF"]),
 P("Sikkim state portal tender notices","https://www.sikkim.gov.in/tender","Government of Sikkim",EP,"Tender notices from departments","no",["HTML","PDF"]),
 P("Urban Development and Housing Department site","https://sikkimudhd.org","UDHD Sikkim",DP,"Urban department information","no",["HTML"])],
 notes="",blocked=["sikkimfred.gov.in: timed out"])
D["TR"]=dict(sfc=dict(name="Fifth Tripura State Finance Commission",number=5,year="2021",url=None,status="np",checked=C,note="Report not found on finance.tripura.gov.in. Per IIPA summaries (June 2025): constituted June 2020, report February 2021, ATRs January 2024 (Panchayats) and February 2024 (Municipalities), award 2021-22 to 2025-26. Source: "+IIPA),
 portals=[P("Tripura eProcurement System","https://tripuratenders.gov.in/nicgep/app","Government of Tripura (NIC GePNIC)",EP,"Live and archived tenders, award of contract","partial",["HTML"]),
 P("Finance Department, Tripura","https://finance.tripura.gov.in","Finance Department, Tripura",BF,"Budget, Output and Outcome Budget, gender budget, budget declaration ATR","no",["PDF"]),
 P("Tripura state portal budget page","https://tripura.gov.in/budget","Government of Tripura",BF,"Budget documents","no",["PDF"]),
 P("PWD Tripura","https://pwd.tripura.gov.in","PWD Tripura",DP,"Works, tenders, notices","no",["HTML","PDF"]),
 P("Urban Development Department, Tripura","https://udd.tripura.gov.in","UDD Tripura","urban dept MIS","Urban schemes and ULB information","no",["HTML","PDF"]),
 P("Drinking Water and Sanitation, Tripura","https://dws.tripura.gov.in","DWS Tripura",DP,"Water supply schemes","no",["HTML","PDF"]),
 P("Tripura Public Grievance Portal","https://grievance.tripura.gov.in/","Government of Tripura","grievance","Grievance lodging and tracking","no",["HTML"]),
 P("RTI Online Tripura","https://rtionline.tripura.gov.in/","Government of Tripura","grievance","Online RTI applications","no",["HTML"])],
 notes="",blocked=[])
D["AN"]=dict(sfc=dict(name="State Finance Commission",number=None,year=None,url=None,status="np",checked=C,note="Union Territory without legislature; no SFC report found (Part IX/IXA SFC provision is for States)."),
 portals=[P("Andaman Public Works Department","https://apwd.and.nic.in","APWD, A&N Administration","works monitoring dashboard","Projects in progress and completed, sanctioned works action plan, enlisted and debarred contractors, monthly expenditure","partial",["HTML","PDF","KMZ"]),
 P("APWD Debarred Contractors","https://apwd.and.nic.in/Contractors/DebarredContractors.htm","APWD","procurement portal","List of debarred contractors","partial",["HTML"]),
 P("APWD Monthly Expenditure (Budgetary Details)","https://apwd.and.nic.in/LeftMenu/BudgetaryDetails.php","APWD",BF,"Monthly expenditure statements","partial",["HTML"]),
 P("A&N RTI page","https://andaman.nic.in/rti/","A&N Administration","grievance","RTI information","no",["HTML"])],
 notes="A&N GePNIC portal eprocure.andaman.gov.in is linked from andaman.nic.in but did not resolve from our network; not listed.",
 blocked=["eprocure.andaman.gov.in: DNS did not resolve","db.and.nic.in/tendersonline: HTTP 500","andaman.gov.in: DNS did not resolve"])
D["LD"]=dict(sfc=dict(name="State Finance Commission",number=None,year=None,url=None,status="np",checked=C,note="Union Territory without legislature; no SFC report found."),
 portals=[P("Lakshadweep eProcurement System","https://tendersutl.gov.in/nicgep/app","UT Administration of Lakshadweep (NIC GePNIC)",EP,"Live and archived tenders, award of contract","partial",["HTML"]),
 P("Lakshadweep tender notices","https://lakshadweep.gov.in/notice_category/tenders","UT Administration of Lakshadweep",EP,"Tender notices from departments","no",["HTML","PDF"]),
 P("Lakshadweep PWD","https://lakshadweep.gov.in/departments/pwd/","PWD Lakshadweep",DP,"Department information","no",["HTML"]),
 P("Directorate of Panchayats, Lakshadweep","https://lakshadweep.gov.in/departments-new/directorate-of-panchayats/","Directorate of Panchayats",DP,"Panchayat information","no",["HTML"]),
 P("Lakshadweep RTI","https://lakshadweep.gov.in/rti/","UT Administration of Lakshadweep","grievance","RTI information and officers","no",["HTML"])],
 notes="",blocked=[])
for k,v in D.items():
    st,name=ST[k]
    o={"st":st,"st_name":name,"ST":k,"as_of":C,"sfc":v["sfc"],"portals":v["portals"],"notes":v["notes"],"blocked":v["blocked"]}
    s=json.dumps(o,ensure_ascii=False,indent=1)
    assert "–" not in s and "—" not in s
    open(OUT+f"portals_{k}.json","w").write(s)
    print(k,len(v["portals"]))
