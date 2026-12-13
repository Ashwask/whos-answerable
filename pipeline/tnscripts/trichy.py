import json
U='https://www.trichycorporation.gov.in/wh-assets/tccdetails/annul_budget/'
b21=U+'budget_21_22_English.pdf'; b22=U+'budget_22_23_English.pdf'; b23=U+'budget_23_24_English.pdf'; b24=U+'budget_24_25_English.pdf'
pn='https://cms.tn.gov.in/cms_migrated/document/docfiles/maws_e_pn_2024_25.pdf'; pn26='https://cms.tn.gov.in/cms_migrated/document/docfiles/maws_e_pn_2025_26.pdf'
L=1e5; C=1e7
rows=[]
def r(t,sec,cost,st,src,asof,also=None,note=None,comp=None):
    rows.append(dict(title=t,sector=sec,cost_rs=cost,status=st,agency='Tiruchirappalli City Municipal Corporation / Tiruchirappalli Smart City Ltd',source=src,source_type='budget',evidence='official',as_of=asof,also_in=also or [],note=note,completion=comp))
A='2023-03'
r('Multi-level car parking with restaurant and commercial complex, West Boulevard Road','urban transport',2118*L,'75% complete, ongoing',b23,A,[b21],'Estimated cost; Rs 1390 lakh spent','2023-04')
r('Multi-level car parking, Kaliamman Temple Street (Srirangam)','urban transport',619*L,'75% complete, ongoing',b23,A,[b21],None,'2023-05')
r('New air-conditioned commercial complex, Puthur daily market','economic infrastructure',2019*L,'75% complete, ongoing',b23,A,[b21],'Budget 2021-22 gave Rs 2091 lakh; latest figure used','2023-05')
r('Commercial complex at Marakkadai (overhead tank complex)','economic infrastructure',943*L,'50% complete, ongoing',b23,A,[b21],'Budget 2021-22 planned at Rs 900 lakh','2023-05')
r('Elevated service reservoir (30 lakh litre) and renovation of water mains, Marakkadai','water supply',789*L,'43% complete, ongoing',b23,A,[b21],None,'2023-07')
r('Fish market and other works, East Boulevard Road','economic infrastructure',1349*L,'98% complete, ongoing',b23,A,[b21,b24],'Budget 2024-25 reports the fish market built under SCM was inaugurated','2023-05')
r('Small market shops, East Boulevard Road','economic infrastructure',629*L,'95% complete, ongoing',b23,A,None,None,'2023-04')
r('Corporation vehicle parking and commercial complex, Madurai Road','urban transport',1460*L,'60% complete, ongoing',b23,A,[b21],'Budget 2021-22 planned at Rs 1400 lakh','2023-05')
r('Service centre and consultancy centre on first floor of Madurai Road commercial complex','economic infrastructure',1182*L,'40% complete, ongoing',b23,A,[b22],'Listed twice (items 9 and 26) in budget 2023-24; one row','2023-05')
r('Water supply distribution mains renovation, Anna Nagar and Puthur (Package I)','water supply',9.59*C,'57% complete, ongoing',b23,A,None,None,'2023-06')
r('Water supply distribution mains renovation, Chinthamani (Package II)','water supply',8.37*C,'46% complete, ongoing',b23,A,[b21],None,'2023-06')
r('Water supply distribution mains renovation, Thillai Nagar (Package III)','water supply',8.42*C,'81% complete, ongoing',b23,A,None,None,'2023-06')
r('Water supply distribution mains renovation, Marakkadai (Package IV)','water supply',10.70*C,'67% complete, ongoing',b23,A,[b21],None,'2023-06')
r('Water supply distribution mains renovation, Malaikottai (Package V)','water supply',1027*L,'75% complete, ongoing',b23,A,[b21],None,'2023-06')
r('Water supply distribution mains renovation, Woraiyur (Package VI)','water supply',7.36*C,'57% complete, ongoing',b23,A,None,None,'2023-06')
r('Renovation of old overhead tanks, Malaikottai, Thillai Nagar, Anna Nagar, Chinthamani (Package VII)','water supply',213*L,'97% complete, ongoing',b23,A,None,None,'2023-06')
r('Radial arms, motor pump sets and diesel generators, Periyar Nagar collector well (WS Package 1)','water supply',933*L,'68% complete, ongoing',b23,A,[pn,b21],'MAWS Policy Note 2024-25 Table 2.31 lists it as ongoing, Rs 9.33 cr','2023-06')
r('Master balance reservoir, water testing lab, footbridge, sumps, SCADA (WS Package 2)','water supply',2035*L,'63% complete, ongoing',b23,A,None,None,'2023-06')
r('Water supply pumping main 17.50 km, Periyar Nagar collector well to ABD reservoirs (WS Package 3)','water supply',22.49*C,'67% complete, ongoing',pn,'2024',[b23],'Cost from MAWS Policy Note 2024-25 Table 2.31 (ongoing); budget 2023-24 gives only Rs 1399 lakh spent')
r('Underground sewerage revamping, ABD Blocks 1, 2 and 2A (Package 1A)','sewerage',7076*L,'42% complete, ongoing',b23,A,[pn,b21],'Policy Note 2024-25 lists as ongoing Rs 70.76 cr','2023-06')
r('Underground sewerage revamping, ABD Blocks 3 and 4 (Package 1B)','sewerage',6203*L,'50% complete, ongoing',b23,A,[pn,b21],'Policy Note 2024-25 lists as ongoing Rs 62.03 cr','2023-06')
r('Underground sewerage revamping, ABD Blocks 5 and 6 (Package 1C)','sewerage',7751*L,'55% complete, ongoing',b23,A,[pn,b21],'Policy Note 2024-25 lists as ongoing Rs 77.51 cr','2023-06')
r('Knowledge centre with library, Palakkarai sub pumping station','social infrastructure',257*L,'85% complete, ongoing',b23,A,[b22],'Budget 2022-23 estimate Rs 250 lakh','2023-05')
r('Knowledge centre with library, Kuthuppappallam','social infrastructure',257*L,'90% complete, ongoing',b23,A,[b22],'Budget 2022-23 estimate Rs 250 lakh','2023-04')
r('Procurement of 27 light SWM vehicles (3.3 cu m)','solid waste',241*L,'procured, in use',b23,A)
r('Procurement of 2 road sweeper vehicles','solid waste',173*L,'completed, in operation',b23,A,[b21])
r('100 battery-operated SWM vehicles','solid waste',220*L,'completed, in use',b23,A)
r('Sir C.V. Raman Memorial STEM Park, Panchakarai, Srirangam','social infrastructure',1555*L,'completed, inaugurated 2022-12-29',b23,A,None,None,'2022-12-29')
r('Rooftop solar on 206 corporation buildings (831 kWp)','energy',644*L,'fully operational',b23,A,[b21,b24],'Budget 2021-22 sanction Rs 671 lakh; latest figure used')
r('Ground-mounted solar power plant 9.60 MWp (4 x 2.4 MWp), Panchappur','energy',50*C,'95% complete, ongoing',b23,A,[b21,b24],'Budget 2023-24 estimate Rs 50 cr; budget 2024-25 says Rs 37.50 cr for the 9.6 MW plant; budget 2021-22 listed a first plant at Rs 1403 lakh plus 3 units at Rs 3750 lakh. One row, Rs 50 cr used','2023-03')
r('Lorry terminal (88 heavy vehicles), East Boulevard Road','urban transport',1463*L,'completed, inaugurated 2022-12-29',b23,A,[b21],'Budget 2021-22 planned lorry parking at Keelaran Road Rs 1400 lakh','2022-12-29')
A1='2021-03'
r('Commercial complex with 52 shops and parking, Thillai Nagar','economic infrastructure',1500*L,'nearing completion',b21,A1,None,'Rs 902.73 lakh spent')
r('SCM grant convergence for UGSS Phase II and III (AMRUT)','sewerage',6561*L,'allocated',b21,A1,None,'SCM grant used as corporation share of AMRUT UGSS; convergence, not standalone SCM work')
r('Bio-mining of legacy waste, Ariyamangalam landfill','solid waste',5234*L,'work underway',b21,A1,None,'Rs 1827 lakh spent')
r('Riverfront development along Uyyakondan channel (2 km)','open spaces',1832*L,'work underway',b21,A1)
r('LED streetlight conversion in ABD area','energy',2340*L,'completed, in public use',b21,A1,[pn26,b24],'Policy Note 2025-26: 8,264 lights replaced at Rs 23.40 cr')
r('Additional shops, Woraiyur daily market','economic infrastructure',47*L,'in use',b21,A1)
r('Retaining walls on Cauvery river banks (3 works)','riverfront',294*L,'in progress',b21,A1)
r('Improvement of Chatram bus stand','urban transport',1883*L,'in progress',b21,A1,None,'Rs 1399.28 lakh spent')
r('Illuminated route direction sign boards in ABD area','urban transport',415*L,'in progress',b21,A1)
r('Ancient park, Butterworth Road, Srirangam','tourism',400*L,'work underway',b21,A1)
r('Painting of 6 stone statues and wall paintings in ancient park','tourism',196*L,'in progress',b21,A1)
r('Rock Fort lighting (DBOT)','tourism',1136*L,'in progress',b21,A1)
r('Butterworth Road smart nutritious noon meal centre and modern toilet','social infrastructure',90*L,'in progress',b21,A1)
r('Metal statues at important road junctions in ABD','urban design',98*L,'being installed',b21,A1)
r('Micro compost centres (4) and 6 shredding machines','solid waste',240*L,'work underway',b21,A1)
r('Daily market, Nandhi Temple Street, Srirangam','economic infrastructure',98*L,'constructed',b21,A1)
r('Storm water drains, culverts and canal retaining walls in ABD (Part I, 50 works)','storm water',4730*L,'underway',b21,A1)
r('Storm water drains, culverts and canal retaining walls in ABD (Part II, 22 works)','storm water',2233*L,'all works completed',b21,A1)
r('Sound and light show, Theppakkulam (DBOT)','tourism',880*L,'in progress',b21,A1)
r('Retaining walls, Rettai Vaikkal and Kottai Vaikkal (2 works)','storm water',330*L,'underway',b21,A1)
for t,s,c in [('Rainwater harvesting on roads in ABD areas','water',180),('Temporary shops for relocation, West Boulevard Road / Marakkadai','economic infrastructure',95),('Central median retaining wall with planters, East Boulevard Road','urban design',150),('7.5 MLD sewage treatment plant at Panchapur (DBOT)','sewerage',1328),('Chatram bus stand additional works (concrete road, retaining walls, electrical)','urban transport',850),('Culverts in ABD areas','storm water',1000),('Panchapur solar complex: lights, CCTV, transformer payment','energy',650),('Panchapur solar complex: roads, guard room, toilets','energy',600),('175 semi-earthen bins and 5 crane vehicles for SWM','solid waste',1400)]:
    r(t,s,c*L,'planned for 2021-22',b21,A1)
for t,c in [('West Boulevard Road (Main Guard Gate to Marakkadai MGR statue)',370),('Tennur Main Road (Puthur to Tennur bridge)',300),('Puthur High Road (Chetti Palam to hospital)',820),('Woraiyur Road (Thiruthanthoni Road junction to DCTC depot)',415),('Woraiyur Hospital Road (CSI Hospital to Thiruthanthoni Road junction)',310),('Vellamandi Road (Gandhi Market to Madurai Road)',225),('Thillai Nagar A1 Cross Road',160)]:
    r('Smart road (CMP paver reformation), '+t,'roads / NMT',c*L,'planned for 2022-23',b22,'2022-03')
spec={"city":"Tiruchirappalli","slug":"tiruchirappalli","projects":rows,
"gap_extra":"Rows are budget-book estimates (corporation budgets 2021-22, 2022-23, 2023-24); 9 rows are 2021-22 'to be carried out' items not traced to completion, and 7 smart roads are 2022-23 budget proposals. Some overlap with packaged works is possible but matched items were merged. Includes Rs 65.61 cr SCM convergence grant to AMRUT UGSS.",
"extra_urls":[U+'budget_25_26_English.pdf','https://www.trichycorporation.gov.in/wh-assets/tccdetails/procurementreports/PR_2024_2025.pdf'],
"tried":"CAG TN SCM audit pages on cag.gov.in returned 404 (Trichy was not a sampled city). trichysmartcity.in/.com unreachable (earlier). Corporation procurement report 2024-25 has no SCM rows. smartnet.niua.org timed out. Budgets 2024-25 and 2025-26 give only aggregates (Rs 1343.05 lakh and Rs 5917.81 lakh for SCM works)."}
json.dump(spec,open('/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/tnscripts/trichy.json','w'))
