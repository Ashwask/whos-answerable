import json
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/more/'
AR='https://web.archive.org/web/20191015211515/https://punesmartcity.in/wp-content/uploads/2018/10/Annual-report-2017-18.pdf'
AR_ORIG='https://punesmartcity.in/wp-content/uploads/2018/10/Annual-report-2017-18.pdf'
PL='https://web.archive.org/web/20191115052858/https://punesmartcity.in/wp-content/uploads/2018/10/Projects-total-cost.pdf'
CR=10**7
def r(t,sec,cost,status,src,stype,asof,note=None,also=None,contractor=None,start=None):
    return {"title":t,"sector":sec,"cost_rs":(round(cost*CR) if cost is not None else None),"status":status,"agency":"Pune Smart City Development Corporation Limited","contractor":contractor,"start":start,"completion":None,"source":src,"source_type":stype,"evidence":"official","as_of":asof,"also_in":also or [],"note":note}
ar=[("Street Redesign 1.5 km pilot (Aundh area)","Transport",25,"ongoing (80% physical progress)"),
("24x7 Water Supply (Tender I, Reservoir Capacity)","Water",70,"ongoing (40% physical progress)"),
("Start Up (start-up zone)","Livability",15,"ongoing (60% physical progress)"),
("Intelligent Road Management, RAMS","Transport",4.09,"ongoing (60% physical progress)"),
("Solar Energy Supply","Electricity and Solar",10,"ongoing (60% physical progress)"),
("Consultancy Service, sponsored by MoUD","Others",2.71,"ongoing (75% physical progress)"),
("Place making and open spaces: Ground for Indian sports","Livability",18,"ongoing (20% physical progress)"),
("Low income skill development and healthcare: Maternity Hospital","Health",21.53,"ongoing (20% physical progress)"),
("Low income skill development and healthcare: Smart schools","Education",41,"ongoing (70% physical progress)"),
("Low income skill development and healthcare: Digital learning school","Education",21,"ongoing (40% physical progress)"),
("Road and road widening (Baner package)","Transport",75.88,"work order issued"),
("Road and road widening (greenfield, Balewadi package)","Transport",153.81,"work order issued"),
("Place making and open spaces, Phase 2","Livability",54.3,"work order issued"),
("Place making and open spaces","Livability",13.26,"work order issued"),
("Smart Health","Health",25,"ongoing (75% physical progress)"),
("Governance and citizen engagement","E-governance",5,"ongoing (40% physical progress)"),
("Smart Elements (Wi-Fi hotspots, variable message displays, public address, emergency call boxes, CCTV, environment sensors)","E-governance and connectivity",156,"ongoing (78% physical progress)"),
("Place making and open spaces (pilot)","Livability",2.92,"completed"),
("Bus ITMS","Transport",53,"completed"),
("Street Lighting","Electricity and Solar",90,"completed"),
("Low income skill development and healthcare","Health",20,"completed"),
("Public Bicycle Sharing","Transport",6,"completed"),
("Baner Road works, Part A","Transport",30.17,"completed"),
("DP road stretch, Part A","Transport",8.17,"completed"),
("DP road stretch, Part B","Transport",5.4,"completed"),
("Street retrofit works in ABB","Transport",2.68,"completed"),
("Place making and open spaces: PMC sites","Livability",2.6,"completed"),
("Place making and open spaces: Murkute garden","Livability",4.97,"completed")]
P=[]
for t,s,c,st in ar:
    note="Estimated project cost as in PSCDCL Annual Report 2017-18 (Directors' report, status of projects); fetched via Internet Archive copy because punesmartcity.in fails TLS verification."
    con=None
    if t.startswith("Smart Elements"):
        con="Larsen & Toubro Ltd."; note+=" Annual report: awarded to L&T in Jan 2017; financial statements note 23 give total awarded cost Rs 155,10,31,444 (incl. taxes)."
    if t.startswith("Street Redesign 1.5"):
        note+=" Financial statements note 23: total project awarded cost Rs 19,72,97,850 (incl. taxes)."
    if t.startswith("Intelligent Road"):
        note+=" Note 23: awarded cost Rs 4,08,81,000."
    P.append(r(t,s,c,st,AR,"spv_annual_report","2018-03-31",note,also=[PL],contractor=con,start=("2017-01" if con else None)))
pl=[("Roads and road widening: Baner Street, 7.5 km","Transport",75),
("Roads and road widening, Phase 2","Transport",292),
("Redesign of streets: Aundh, Mahadji Shinde, 0.8 km","Transport",13),
("Redesign of streets: balance Aundh, 4.2 km","Transport",40),
("Road painting","Transport",7),("Road plantation","Transport",5),
("Smart parking","Transport",20),("Bus stops (revamp 54 stations)","Transport",4),
("Bus Rapid Transit System, Phase II","Transport",35),("Express airport services","Transport",3),
("Solid waste management (ABB)","Waste",32),("Sanitation (ABB)","Waste",9),("Rainwater harvesting","Water",9),
("Riverfront development (ABB)","Water",89),("Security: CCTV cameras (ABB)","Livability",10),
("Fire stations and disaster management","Livability",8),
("Adaptive Traffic Management System (pan city)","Transport",260),
("Bus System ITMS, Phase II","Transport",25),
("Water 24x7: smart meters and pipeline, Tender II","Water",65),("Water 24x7, Tender III","Water",100),
("Smart Tourism (heritage, zoo, environment)","Livability",37)]
for t,s,c in pl:
    P.append(r(t,s,c,None,PL,"spv_annual_report","2018-10","Listed with funding type 'Smart City mission' in PSCDCL document 'Projects with Total Project Cost' (uploaded Oct 2018; Internet Archive copy). Planned project cost; the document publishes no status."))
cost=sum(p['cost_rs'] for p in P if p['cost_rs'])
d={"city":"Pune","projects":P,
"reconciled":{"rows":len(P),"cost_rs":cost,"official_total_projects":55,"official_total_cost_rs":33330000000,
"gap_note":f"{len(P)} rows vs 55 official projects; Rs {cost/1e7:.0f} cr vs Rs 3,333 cr. All rows are from 2018 PSCDCL documents (Annual Report 2017-18 status table of 28 projects, and the Oct 2018 project cost list, SCM-funded items only). Costs are 2018 estimates, not final; later status (all 55 completed as on 1 Mar 2026 per MoHUA) not itemised in any reachable source. Excluded from the 2018 list: PPP items (transit hub Rs 1,250 cr, smart poles Rs 420 cr, optical fibre Rs 200 cr, device to device Rs 45 cr, STP, e-rickshaws, street furniture, Naidu STP energy), items funded by other missions (electric buses Rs 403 cr, river cleaning, affordable housing, water 24x7 Tender II and III convergence Rs 165 cr) and admin and office Rs 81 cr. Some 2018 list items may be the same works as AR rows under different names (e.g. Baner package 10.2 km Rs 76 cr = AR Road and road widening Rs 75.88 cr; Balewadi package Rs 154 cr = AR greenfield Rs 153.81 cr; these were merged)."},
"source_urls":[AR,AR_ORIG,PL,"https://punesmartcity.in/wp-content/uploads/2018/10/Projects-total-cost.pdf","https://opendata.pmc.gov.in/opendata/PMCReports/PSCDCL-Smart-City-Proposal-Presentation.pdf","https://web.archive.org/web/20221029073647/https://punesmartcity.in/wp-content/uploads/2017/11/List-of-pune-smart-city-projects.pdf"],
"tried_not_found":"punesmartcity.in fails TLS (used Internet Archive copies of PSCDCL PDFs only). AGM-2019-2020.pdf and FY 18-19 signed balance sheet Archive copies come back truncated at 1 MB (unreadable). CAG Report 11 of 2025 (national SCM performance audit) Chapter 4 has no Maharashtra city; CAG Maharashtra ULB report 2025 Chapter II has no Smart City paragraph. Parliament answers in local corpus give city totals and sector aggregates only. rsdebate.nic.in links redirect to a landing page. smartnet.niua.org, smartcities.gov.in not tried (known down)."}
json.dump(d,open(B+'cities/pune.json','w'),indent=1,ensure_ascii=False)
print(len(P),cost/1e7)
