import json,sys
sys.path.insert(0,'..'); from states import ST
C="2026-12-12"; OUT='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports/'
def P(name,url,owner,kind,pub,mr,fmts): return dict(name=name,url=url,owner=owner,kind=kind,publishes=pub,machine_readable=mr,formats=fmts,status="official",checked=C)
D={}
D['GJ']=dict(sfc=dict(name="Gujarat State Finance Commission report",number=None,year=None,url=None,status="np",checked=C,note="No Gujarat SFC report found on any official Gujarat government site. Fourth SFC exists per official references, but its report is not published online as far as found."),
portals=[P("Gujarat Finance Department: Budget documents","https://financedepartment.gujarat.gov.in/budget.html","Finance Department, Government of Gujarat","budget/finance portal","State budget documents, budget in brief, budget speech, modified budget","partial",["PDF","HTML"]),
P("Cyber Treasury Gujarat","https://cybertreasury.gujarat.gov.in/","Directorate of Accounts and Treasuries, Gujarat","budget/finance portal","Online challan and treasury payment services","no",["HTML"]),
P("nProcure: Gujarat e-tendering","https://tender.nprocure.com/","Government of Gujarat (operated by (n)Code Solutions)","procurement portal","State department and PSU tenders","partial",["HTML","PDF"]),
P("SWAGAT online grievance portal","https://swagat.gujarat.gov.in/","Chief Minister's Office, Gujarat","grievance","Citizen grievance registration and status","no",["HTML"]),
P("Roads and Buildings Department","https://rnb.gujarat.gov.in/","Roads and Buildings Department, Gujarat","works monitoring dashboard","Department notices, road and building works information","no",["HTML","PDF"]),
P("Urban Development and Urban Housing Department","https://udd.gujarat.gov.in/","UD and UHD, Gujarat","scheme MIS","Urban schemes, GRs and department documents","no",["HTML","PDF"]),
P("Panchayat, Rural Housing and Rural Development Department","https://panchayat.gujarat.gov.in/","PRH and RD Department, Gujarat","scheme MIS","Panchayat and rural development schemes and orders","no",["HTML","PDF"]),
P("Surat Smart City","https://www.suratsmartcity.com/","Surat Smart City Development Ltd","works monitoring dashboard","Smart City projects and SPV disclosures for Surat","no",["HTML","PDF"]),
P("Amdavad Municipal Corporation","https://ahmedabadcity.gov.in/","Amdavad Municipal Corporation","budget/finance portal","AMC budgets, tenders and civic services","partial",["HTML","PDF"])],
notes="No state open data portal found (Gujarat has a data governance framework GR but no public dataset portal located). Gujarat Water Supply and Sewerage Board domain did not resolve.",
blocked=["www.nprocure.com: no route to host (tender.nprocure.com works)","gwssb.gujarat.gov.in: DNS did not resolve","gil.gujarat.gov.in/cm_dashboard: 404"])
D['RJ']=dict(sfc=dict(name="Interim Report of the Seventh State Finance Commission Rajasthan (for 2025-2026)",number=7,year="2025-26",url="https://finance.rajasthan.gov.in/docs/fincommission/InterimReport7SFC2025-26.pdf",status="official",checked=C,note="Latest is the 7th SFC interim report. Full Sixth SFC report (for 2020-2025) at https://finance.rajasthan.gov.in/docs/fincommission/FC6.pdf ; all SFC reports 1 to 6 listed at https://finance.rajasthan.gov.in/website/StateFinanceCommission.aspx"),
portals=[P("Jan Soochna Portal","https://jansoochna.rajasthan.gov.in/","Government of Rajasthan (DoIT and C)","works monitoring dashboard","Section 4(2) RTI proactive disclosure across departments: scheme beneficiaries, works, rations, pensions","partial",["HTML"]),
P("Finance Department: State Budget Documents","https://finance.rajasthan.gov.in/website/StateBudgetAll.aspx","Finance Department, Rajasthan","budget/finance portal","Budget volumes incl. PWD works detail (Vol 4c), Output-Outcome Budget, SFC reports","partial",["PDF"]),
P("Rajasthan State Public Procurement Portal (SPPP)","https://sppp.rajasthan.gov.in/","Finance Department, Rajasthan","procurement portal","All state procurement notices, bids and awards under RTPP Act","partial",["HTML","PDF"]),
P("e-Procurement Rajasthan","https://eproc.rajasthan.gov.in/","Government of Rajasthan (NIC GePNIC)","procurement portal","Online tenders, corrigenda and results","partial",["HTML"]),
P("IFMS 3.0 Rajasthan","https://ifms.rajasthan.gov.in/","Finance Department, Rajasthan","budget/finance portal","Integrated financial management system (budget, treasury, payments)","no",["HTML"]),
P("Rajkosh","https://rajkosh.rajasthan.gov.in/","Treasuries and Accounts, Rajasthan","budget/finance portal","Treasury accounts and expenditure reports","partial",["HTML"]),
P("Rajasthan Sampark (181)","https://sampark.rajasthan.gov.in/","Government of Rajasthan","grievance","Citizen grievance registration and disposal status","no",["HTML"]),
P("PWD Rajasthan sectoral portal","https://pwd.rajasthan.gov.in/","Public Works Department, Rajasthan","works monitoring dashboard","Department works, roads and orders","no",["HTML","PDF"]),
P("PHED Rajasthan: System for Water Information Management","https://phed.rajasthan.gov.in/","Public Health Engineering Department, Rajasthan","scheme MIS","Water supply schemes and department information","partial",["HTML"])],
notes="State open data portal (opendata.rajasthan.gov.in) did not resolve on 2026-12-12; Jan Soochna Portal is the main transparency portal.",
blocked=["opendata.rajasthan.gov.in: DNS did not resolve","lsg.urban.rajasthan.gov.in: TLS certificate failed / no connection"])
D['MP']=dict(sfc=dict(name="Madhya Pradesh State Finance Commission report",number=None,year=None,url=None,status="np",checked=C,note="Not found online. Finance Department site (finance.mp.gov.in) returned 403 to automated requests, so its SFC page could not be checked."),
portals=[P("MP eProcurement System","https://mptenders.gov.in/nicgep/app","Government of Madhya Pradesh (NIC GePNIC)","procurement portal","Tenders, corrigenda and award results for state departments","partial",["HTML"]),
P("CM Helpline 181","https://cmhelpline.mp.gov.in/","Government of Madhya Pradesh","grievance","Citizen grievance registration and status","no",["HTML"]),
P("Urban Development and Housing Department","https://www.mpurban.gov.in/","UDHD, Madhya Pradesh","scheme MIS","Urban schemes, ULB orders and documents","no",["HTML","PDF"]),
P("Panchayat and Rural Development Department","https://prd.mp.gov.in/","P and RD, Madhya Pradesh","scheme MIS","Panchayat and rural schemes information","no",["HTML","PDF"]),
P("MP State Electronics Development Corporation","https://mpsedc.mp.gov.in/","MPSEDC","scheme MIS","State IT agency hosting e-governance services","no",["HTML"])],
notes="Thin: Finance Department, PWD and e-Nagarpalika portals blocked or unreachable. No state open data portal found.",
blocked=["finance.mp.gov.in: HTTP 403","mppwd.gov.in: HTTP 403","mpenagarpalika.gov.in: timed out","www.mptreasury.org: timed out"])
D['CG']=dict(sfc=dict(name="Chhattisgarh State Finance Commission report",number=None,year=None,url=None,status="np",checked=C,note="Not found online on Chhattisgarh govt sites; finance.cg.gov.in budget section returned 403."),
portals=[P("Chhattisgarh eProcurement (CHIPS)","https://eproc.cgstate.gov.in/CHEPS/","CHiPS, Government of Chhattisgarh","procurement portal","State tenders and award details","partial",["HTML"]),
P("Finance Department Chhattisgarh","https://finance.cg.gov.in/","Finance Department, Chhattisgarh","budget/finance portal","Budget documents and finance orders","partial",["PDF","HTML"]),
P("Jandarshan","https://jandarshan.cg.nic.in/","Government of Chhattisgarh","grievance","Citizen grievance registration and status","no",["HTML"]),
P("PWD Chhattisgarh","https://pwd.cg.nic.in/","Public Works Department, Chhattisgarh","works monitoring dashboard","Road and building works, tenders and orders","no",["HTML","PDF"]),
P("PHED Chhattisgarh","https://phed.cg.gov.in/","Public Health Engineering Department, Chhattisgarh","scheme MIS","Water supply schemes information","no",["HTML"]),
P("Panchayat and Rural Development Department","https://prd.cg.gov.in/","P and RD, Chhattisgarh","scheme MIS","Panchayat and rural schemes information","no",["HTML"]),
P("Chhattisgarh state portal","https://cgstate.gov.in/","Government of Chhattisgarh","budget/finance portal","State portal linking departments and documents","no",["HTML"])],
notes="No state open data portal found.",
blocked=["finance.cg.gov.in/budget: HTTP 403","uad.cg.gov.in: timed out","ekosh.cg.nic.in: no connection"])
D['DL']=dict(sfc=dict(name="Report of the Fourth Delhi Finance Commission",number=4,year="2014",url="https://fifthdfc.delhi.gov.in/sites/default/files/inline-files/4th_dfc.pdf",status="official",checked=C,note="Latest published report is the Fourth DFC (ATR in Legislative Assembly Bulletin 02 Dec 2015, at https://fifthdfc.delhi.gov.in/dfcm/fourth-delhi-finance-commission). Fifth DFC has a site but 'No content available' on its report status page as of 2026-12-12."),
portals=[P("Finance Department GNCTD","https://finance.delhi.gov.in/","Finance Department, GNCTD","budget/finance portal","Budget, demands for grants per department","partial",["PDF","HTML"]),
P("Planning Department GNCTD","https://delhiplanning.delhi.gov.in/","Planning Department, GNCTD","budget/finance portal","Outcome Budget, scheme write-ups, Economic Survey","partial",["PDF"]),
P("Delhi Government e-Procurement","https://govtprocurement.delhi.gov.in/","GNCTD (NIC GePNIC)","procurement portal","Tenders and award results of Delhi govt departments","partial",["HTML"]),
P("Public Grievance Monitoring System","https://pgms.delhi.gov.in/","Public Grievances Commission, GNCTD","grievance","Citizen grievances and status","no",["HTML"]),
P("PWD Delhi","https://www.pwddelhi.gov.in/","Public Works Department, GNCTD","works monitoring dashboard","Works, tenders and circulars","no",["HTML","PDF"]),
P("Delhi Jal Board","https://delhijalboard.delhi.gov.in/","Delhi Jal Board","budget/finance portal","DJB budget documents, projects and tenders","no",["HTML","PDF"]),
P("Municipal Corporation of Delhi portal","https://mcdonline.nic.in/portal","Municipal Corporation of Delhi","budget/finance portal","MCD budgets, property tax, works and services","partial",["HTML","PDF"]),
P("New Delhi Municipal Council","https://ndmc.gov.in/","NDMC","budget/finance portal","NDMC budget volumes and services","no",["HTML","PDF"]),
P("Delhi Transport Stack (Open Transit Data)","https://delhi.transportstack.in/","Transport Department, GNCTD","open data portal","Open transit data feeds (GTFS) for Delhi buses","yes",["API","CSV"])],
notes="No general state open data portal found.",blocked=["www.delhi.gov.in: HTTP 400 to script"])
D['CH']=dict(sfc=dict(name="Chandigarh Finance Commission report",number=None,year=None,url=None,status="np",checked=C,note="Chandigarh (UT without legislature) has a Finance Commission provision under section 84A of the Punjab Municipal Corporation Law (Extension to Chandigarh) Act 1994, but MC Chandigarh grants follow Delhi Finance Commission recommendations; no Chandigarh FC report found online."),
portals=[P("Chandigarh Administration portal","https://chandigarh.gov.in/","Chandigarh Administration","budget/finance portal","Department pages, notifications and documents","no",["HTML","PDF"]),
P("Chandigarh e-Tendering","https://etenders.chd.nic.in/","Chandigarh Administration (NIC GePNIC)","procurement portal","Tenders and award results","partial",["HTML"]),
P("Municipal Corporation Chandigarh","https://mcchandigarh.gov.in/","Municipal Corporation Chandigarh","budget/finance portal","MC budgets, works and agendas","no",["HTML","PDF"]),
P("Chandigarh Smart City","https://chandigarhsmartcity.in/","Chandigarh Smart City Ltd","works monitoring dashboard","Smart City projects and SPV disclosures","no",["HTML","PDF"]),
P("Sampark Chandigarh e-payment","https://sampark.chd.nic.in/","Chandigarh Administration","scheme MIS","Citizen utility bill and service payments","no",["HTML"])],
notes="Thin UT. No open data portal.",blocked=["chdpr.gov.in: TLS certificate failed"])
D['JK']=dict(sfc=dict(name="J and K Finance Commission for Panchayats and Municipalities report",number=None,year=None,url=None,status="np",checked=C,note="Enabling law: J&K State Finance Commission for Panchayats and Municipalities Act 2011 (India Code). No report found on official sites."),
portals=[P("Department of Finance J&K","https://jakfinance.jk.gov.in/","Finance Department, UT of J&K","budget/finance portal","Budget documents, orders, circulars","partial",["PDF","HTML"]),
P("BEAMS: Budget Estimation Allocation Monitoring System","https://beams.jk.gov.in/","Finance Department, UT of J&K","works monitoring dashboard","Budget allocation, release and expenditure monitoring incl. geo-tagged capex works","partial",["HTML"]),
P("J&K e-Procurement","https://jktenders.gov.in/","UT of J&K (NIC GePNIC)","procurement portal","Tenders and award results","partial",["HTML"]),
P("Jammu Municipal Corporation","https://jmc.jk.gov.in/","Jammu Municipal Corporation","budget/finance portal","JMC notices, works and documents","no",["HTML","PDF"]),
P("Srinagar Smart City","https://www.smcsrinagar.in/","Srinagar Smart City Ltd","works monitoring dashboard","Smart City projects and news","no",["HTML"]),
P("J&K Single Window System","https://singlewindow.jk.gov.in/","UT of J&K","scheme MIS","Investment clearances and department best-practice documents","no",["HTML","PDF"])],
notes="EMPOWERMENT capex works portal (janbhagidari.gov.in) did not respond on 2026-12-12, so not listed. JK grievance (JKIGRAMS) URL not verified.",
blocked=["janbhagidari.gov.in: no connection","jk.gov.in: timed out","jammusmartcity.in: HTTP 525"])
D['LA']=dict(sfc=dict(name="Ladakh Finance Commission report",number=None,year=None,url=None,status="np",checked=C,note="Ladakh is a UT without legislature; no finance commission report found. Local bodies are LAHDC Leh and Kargil."),
portals=[P("UT Ladakh Administration portal","https://ladakh.gov.in/","Administration of UT Ladakh","budget/finance portal","Department notices, orders and past tenders","no",["HTML","PDF"]),
P("Ladakh e-Procurement","https://tenders.ladakh.gov.in/","Administration of UT Ladakh (NIC GePNIC)","procurement portal","Tenders, corrigenda and results","partial",["HTML"]),
P("Ladakh past tenders","https://ladakh.gov.in/past-notices/tenders/","Administration of UT Ladakh","procurement portal","Archive of tender notices","no",["HTML","PDF"]),
P("District Leh","https://leh.nic.in/","District Administration Leh","scheme MIS","District notices, tenders, schemes","no",["HTML","PDF"]),
P("District Kargil","https://kargil.nic.in/","District Administration Kargil","scheme MIS","District notices, tenders, schemes","no",["HTML","PDF"])],
notes="Thin UT. LAHDC sites not verified.",blocked=[])
D['DN']=dict(sfc=dict(name="DNH and DD Finance Commission report",number=None,year=None,url=None,status="np",checked=C,note="UT without legislature; no finance commission report found online."),
portals=[P("UT of DNH and DD Administration portal","https://ddd.gov.in/","UT Administration of DNH and DD","budget/finance portal","Department notices, orders, documents","no",["HTML","PDF"]),
P("DNH and DD e-Tendering","https://ddtenders.gov.in/","UT Administration (NIC GePNIC)","procurement portal","Tenders and award results","partial",["HTML"]),
P("Dadra and Nagar Haveli district portal","https://dnh.gov.in/","District Administration DNH","scheme MIS","District notices and schemes","no",["HTML","PDF"]),
P("Daman district portal","https://daman.nic.in/","District Administration Daman","scheme MIS","District notices and schemes","no",["HTML","PDF"]),
P("Diu district portal","https://diu.gov.in/","District Administration Diu","scheme MIS","District notices and schemes","no",["HTML","PDF"]),
P("Silvassa Smart City","https://silvassasmartcity.in/","Silvassa Smart City Ltd","works monitoring dashboard","Smart City projects for Silvassa","no",["HTML"]),
P("Diu Smart City","https://www.diusmartcity.com/","Diu Smart City Ltd","works monitoring dashboard","Smart City projects for Diu","no",["HTML"])],
notes="Thin UT. Same files apply to DD (lead copies).",blocked=[])
for k,v in D.items():
    st,nm=ST[k]; o={"st":st,"st_name":nm,"ST":k,"as_of":C}; o.update(sfc=v['sfc'],portals=v['portals'],notes=v['notes'],blocked=v['blocked'])
    s=json.dumps(o,ensure_ascii=False)
    assert '—' not in s and '–' not in s
    open(OUT+f'portals_{k}.json','w').write(s); print(k,len(v['portals']))
