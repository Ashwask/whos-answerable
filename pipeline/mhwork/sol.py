import json
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/more/'
SCP='https://web.archive.org/web/20240623001323/https://smartnet.niua.org/sites/default/files/resources/Solapur_projects.pdf'
SCPO='https://smartnet.niua.org/sites/default/files/resources/Solapur_projects.pdf'
CW='https://www.constructionworld.in/urban-infrastructure/smart-cities-projects/Modi-lays-foundation-stone-for-Rs-11-billion-projects-in-Maharashtra/20146'
A='Solapur City Development Corporation Limited'
rows=[("ABD: 100% waste management (44 waste collection vehicles and street sweeping machine, smart bins, waste transfer station, e-toilets)","Waste",34),
("ABD: NMT infrastructure, redesigning of 126 km street sections","Transport",268),("ABD: development of 12 km cycle tracks","Transport",4),
("ABD: clean and efficient energy (8,330 solar street lights, 4,630 smart poles, rooftop solar PV, underground cabling)","Energy",154),
("ABD: efficient transportation (140 bus queue shelters, bus depot and commercial complex, 16 junctions with CCTV and ITS, area surveillance, smart parking, railway station development, bypass and grade separator)","Transport",976),
("ABD: efficient water supply (111 km distribution network, smart meters, storage)","Water",96),
("ABD: efficient waste water recycling (refurbishment of sewerage collection network, tertiary treatment plant)","Sewerage",284),
("ABD: efficient use of public spaces (Siddheshwar lake area, parks and gardens, light and sound show, night market)","Public spaces",94),
("ABD: other costs","Others",58),("Pan city: metering for water supply connections","Water",180),
("Pan city: mapping of utilities and implementation of SCADA","Water",54),("Pan city: vehicle tracking and monitoring system","ICT",10),
("Pan city: provision of bulk meters","Water",30),("Pan city: service level data and analytics centre","ICT",5)]
P=[]
for t,s,c in rows:
    P.append({"title":t,"sector":s,"cost_rs":c*10**7,"status":"proposed (SCP)","agency":A,"contractor":None,"start":None,"completion":None,"source":SCP,"source_type":"scp","evidence":"official","as_of":None,"also_in":[],"note":"'List of Projects as per Smart City Proposal: Solapur' (NIUA SmartNet resource; read via Internet Archive copy because smartnet.niua.org times out). Cost is the SCP head cost, excluding DPR, PMC and O&M per the document's note. Proposal, not implementation status."})
P.append({"title":"Water supply and sewerage system, area based development (Solapur smart city area)","sector":"Water and sewerage","cost_rs":244*10**7,"status":"foundation stone laid","agency":A,"contractor":None,"start":"2019-01","completion":None,"source":CW,"source_type":"news","evidence":"reported","as_of":"2019-01-11","also_in":[],"note":"Construction World, 11 Jan 2019: PM laid foundation stone of Rs 244 crore water supply and sewerage system under ABD. Probably the implementation of SCP heads 'efficient water supply' (Rs 96 cr) plus 'efficient waste water recycling' (Rs 284 cr); not merged since the scope split is not stated."})
cost=sum(p['cost_rs'] for p in P)
d={"city":"Solapur","projects":P,"reconciled":{"rows":len(P),"cost_rs":cost,"official_total_projects":49,"official_total_cost_rs":15870000000,
"gap_note":f"{len(P)} rows vs 49 official projects; Rs {cost/1e7:.0f} cr summed, but 14 rows are SCP heads (Rs 2,247 cr proposed) to be excluded from implemented reconciliation; only one implementation row (Rs 244 cr ABD water and sewerage, reported). Official completed portfolio is Rs 1,587 cr; no project-level list of the 49 GMIS projects located."},
"source_urls":[SCP,SCPO,CW,"https://www.constructionworld.in/urban-infrastructure/smart-cities-projects/a-sneak-peek-into-seven-smart-cities-from-maharashtra/37110"],
"tried_not_found":"No SPV website found (solapursmartcity.com/.in, smartsolapur.in have no Internet Archive PDFs). smartnet.niua.org not hit directly (known down); used Archive copy. eparlib.sansad.in Lok Sabha UQ 2777 on Ujani-Solapur pipeline timed out. Rs 842 cr Ujani parallel pipeline figure only in Projects Today (trade database, redirected; not used). CAG reports: no Solapur Smart City content found. Construction World Oct 2022 CEO interview gives counts (50 projects, 34 completed) but no costs."}
json.dump(d,open(B+'cities/solapur.json','w'),indent=1,ensure_ascii=False); print(len(P),cost/1e7)
