import json
b='https://www.tnurbantree.tn.gov.in/tiruppur/wp-content/uploads/sites/145/2023/03/BUDGET-2023-24.pdf'
pn='https://cms.tn.gov.in/cms_migrated/document/docfiles/maws_e_pn_2024_25.pdf'
C=1e7; rows=[]
N='Tiruppur Corporation Budget 2023-24 (Tamil), Smart City section; translated; estimated cost'
L=[("Noyyal river development, 6.70 km (retaining walls, sewer channel, STP, walkway, roads, lighting, parks)","riverfront",184.71,"in progress"),
("Old bus stand redevelopment (Muthamizh Arignar Kalaignar M. Karunanidhi bus stand), Kamarajar Road","urban transport",38.81,"completed, in use"),
("New bus stand redevelopment, Perumanallur Road","urban transport",31.18,"nearing completion"),
("New daily market building, Kamaraj Road","economic infrastructure",30.28,"in progress"),
("New flower market, Easwaran Kovil Street","economic infrastructure",4.68,"completed, in use"),
("Fish market","economic infrastructure",2.28,"completed, in use"),
("Market with basic amenities, Thennampalayam (weekly market converted to daily market)","economic infrastructure",13.46,"completed, in use"),
("Multi-level car parking near old bus stand, Kamarajar Road","urban transport",19.02,"completed, in use"),
("Multi-level car parking near Town Hall, Kumaran Road","urban transport",12.54,"in progress"),
("Convention centre at Town Hall","economic infrastructure",54.36,"in progress"),
("Smart concrete roads with UGD, utility ducts, footpaths, markings and street lights","roads / NMT",170.23,"completed, in use"),
("Integrated Command and Control Centre at corporation main office","ICT (pan-city)",10.74,"completed, in use"),
("Major storm water drains draining to Noyyal river","storm water",45.16,"completed"),
("LED street lights: 6,604 tube lights converted and 3,263 new LED lights","energy",17.60,"completed, in use"),
("Rooftop solar on 81 corporation buildings","energy",2.44,"installed"),
("4.8 MW solar power plant at Iduvai","energy",28.30,"installed"),
("2.0 MW solar power plant at Iduvai","energy",12.37,"installed"),
("Library and knowledge centre at Nanjappa Boys Higher Secondary School","education",2.61,"completed"),
("Street name signages and maps","urban design",6.58,"completed, in use")]
for t,s,c,st in L:
    d=dict(title=t,sector=s,cost_rs=c*C,status=st,agency='Tiruppur Smart City Ltd / Tiruppur City Municipal Corporation',source=b,source_type='budget',evidence='official',as_of='2023-03',also_in=[],note=N)
    if t.startswith('New bus stand'): d['also_in']=[pn]; d['note']+='; MAWS Policy Note 2024-25 photo caption gives Rs 30.60 cr for bus stand redevelopment under SCM'
    if 'Kumaran Road' in t: d['also_in']=[pn]; d['note']+='; MAWS Policy Note 2024-25 photo caption gives Rs 12.87 cr for an MLCP in Tiruppur under SCM'
    rows.append(d)
spec={"city":"Tiruppur","slug":"tiruppur","projects":rows,
"gap_extra":"Budget 2023-24 states 28 works under SCM at Rs 986.05 cr; 19 rows found. National total Rs 2,833 cr for 28 projects includes a large convergence item (likely the AMRUT Rs 1,120.57 cr 4th water scheme, not counted here as the source labels it AMRUT).",
"extra_urls":['https://www.tnurbantree.tn.gov.in/tiruppur/budget-details-2/','https://www.tnurbantree.tn.gov.in/tiruppur/tiruppursmartcitylimited/'],
"tried":"CAG TN SCM audit (Tiruppur was a sampled city) pages 404 on cag.gov.in. tiruppursmartcity.in down, .com 404 (earlier). tnurbantree Tiruppur Smart City Ltd page has no project list. Other budget years not parsed for time."}
json.dump(spec,open('/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/tnscripts/tiruppur.json','w'))
