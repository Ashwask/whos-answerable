import json,re
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/more/'
SRC='https://web.archive.org/web/20221223210412/https://aurangabadsmartcity.in/assets/career/Project_Dashboard_.pdf'
rows=[("Master System Integrator","ICT","Completed",176.58),("Integrated Municipal E-Governance System","E-governance","On going",26.99),
("Geographic Information System survey for Aurangabad city","E-governance","On going",11.79),("Integrated Security and Operations Platform","ICT","On going",28.73),
("Zoological Park P1: construction of compound wall","Tourism and environment","On going",15.55),("Zoological Park P2: construction of internal infrastructure","Tourism and environment","On going",70.78),
("Zoological Park P3: construction of animal headquarters, admin buildings and landscaping including surveillance elements","Tourism and environment","On going",114.17),
("Concrete approach road to Safari Park","Transport","On going",4.63),("Bitumen approach road to Safari Park","Transport","On going",6.43),
("Land acquisition for approach road (Safari Park)","Transport","On going",12.00),("Conservation and restoration of heritage gates","Heritage","Completed",3.27),
("Smart City Bus","Transport","Completed",236.50),("Installation of bus sign poles","Transport","Completed",0.30),("Roof top solar panels","Energy","Completed",0.47),
("Smart Education Summer","Education","Completed",0.04),("Covid-19 pandemic management","Health","Completed",2.42),("Procurement of delineators","Transport","Completed",2.39),
("Development of bicycle track: Khijri Gate to TV centre","Transport","Completed",0.34),("Development of bicycle track: MGM to Central Naka","Transport","Completed",0.15),
("Love Aurangabad","Public spaces","Completed",0.84),("Conservation of Shahgunj Clock Tower","Heritage","Completed",0.29),("Sweeping machine","Sanitation","Completed",0.99),
("IT infrastructure for e-governance","E-governance","Completed",5.48),("Light House","Skill development","Completed",0.74),("Avenger Garden","Public spaces","Completed",1.99),
("Stage mechanism for Sant Eknath Rang Mandir","Culture","Completed",0.83),("Operations Command and Control Centre and Smart City headquarter building","ICT","Completed",9.01),
("Operations Command and Control Centre war room","ICT","Completed",2.61),("Retrofitting and refurbishment of Maulana Azad Research Centre","Heritage","On going",0.20),
("Construction of bus depot","Transport","On going",23.95),("Development of Shiv Srishti under Kranti Chowk flyover","Public spaces","On going",2.46),
("Solar project at Operations Command and Control Centre","Energy","Completed",1.23),("Smart traffic signals","Transport","Completed",1.08),
("Facade lighting of heritage gates","Heritage","On going",1.51),("Smart schools","Education","On going",68.23),("Refurbishment of Sant Tukaram Natya Gruha","Culture","On going",8.54),
("Smart health centres","Health","On going",17.80),("Streets for People","Public spaces","Completed",0.14),("Illumination of Kranti Chowk","Public spaces","On going",0.66),
("Smart Roads Packages 1, 2 and 3","Transport","On going",75.05),("Preparation of Comprehensive Mobility Plan and Detailed Project Report for Metro","Transport","On going",7.72)]
P=[]
for t,s,st,c in rows:
    n="Total project cost (Rs crore) and status from ASCDCL 'Project Dashboard' PDF on aurangabadsmartcity.in (Internet Archive capture 2022-12-23; live site fails TLS verification)."
    if t.startswith("Smart Roads"): n+=" The dashboard shows one cost figure (Rs 75.05 cr) against the three Smart Roads packages together."
    P.append({"title":t,"sector":s,"cost_rs":round(c*1e7),"status":st.lower().replace("on going","ongoing"),"agency":"Aurangabad Smart City Development Corporation Limited","contractor":None,"start":None,"completion":None,"source":SRC,"source_type":"spv_annual_report","evidence":"official","as_of":"2022-12","also_in":[],"note":n})
cost=sum(p['cost_rs'] for p in P)
d={"city":"Aurangabad","projects":P,"reconciled":{"rows":len(P),"cost_rs":cost,"official_total_projects":47,"official_total_cost_rs":28350000000,
"gap_note":f"{len(P)} rows (43 dashboard lines, Smart Roads packages 1 to 3 merged) vs 47 official projects; Rs {cost/1e7:.0f} cr vs Rs 2,835 cr. The ASCDCL dashboard (captured Dec 2022) omits the large convergence water supply work (Parliament RS UQ 1982 of 7 Aug 2023 shows Aurangabad WASH work orders of Rs 1,680 cr, not itemised by name), which explains most of the cost gap. Statuses are as of late 2022; MoHUA reports 45 of 47 completed by 1 Mar 2026."},
"source_urls":[SRC,"https://aurangabadsmartcity.in/assets/career/Project_Dashboard_.pdf","https://sansad.in/getFile/annex/260/AU1982.pdf?source=pqars"],
"tried_not_found":"aurangabadsmartcity.in fails TLS (used Internet Archive copy only). Archive copies of ASCDCL FY 2021-22 annual report and 'Details of Expenditure and Grant Utilization' PDF are truncated at 1 MB and unreadable. CAG Report 11 of 2025 Chapter 4 has no Maharashtra city. No CAG Maharashtra Smart City paragraph found."}
json.dump(d,open(B+'cities/aurangabad.json','w'),indent=1,ensure_ascii=False); print(len(P),cost/1e7)
