import json
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/more/'
L60='https://web.archive.org/web/20201101100648/https://smartnet.niua.org/sites/default/files/resources/List-of-Projects-60-Cities.pdf'
L60O='https://smartnet.niua.org/sites/default/files/resources/List-of-Projects-60-Cities.pdf'
NOTE="From 'List of Projects of Rs. 100 Crore and above as per SCPs of 60 Smart Cities' (NIUA SmartNet resource, read via Internet Archive copy since smartnet.niua.org times out). SCP proposal cost; not implementation status. Only SCP projects of Rs 100 cr and above are listed in this document."
def scp(t,s,c,ag):
    return {"title":t,"sector":s,"cost_rs":round(c*1e7),"status":"proposed (SCP)","agency":ag,"contractor":None,"start":None,"completion":None,"source":L60,"source_type":"scp","evidence":"official","as_of":None,"also_in":[],"note":NOTE}
K='Smart Kalyan Dombivli Development Corporation Limited'
P=[scp("ABD retrofit: Kalyan station precinct improvement","Transport",426.75,K),
scp("ABD retrofit: processing and treatment at Umbarde (waste to energy)","Waste",190.00,K),
scp("ABD retrofit: lake interlinking and realigning of storm water drains","Water / drainage",120.00,K),
scp("ABD retrofit: development of physical and social trunk infrastructure","Infrastructure",115.30,K),
scp("Pan city: City Service Management Centre, smart water management","ICT / water",118.73,K),
scp("Pan city: safety and surveillance system","ICT",125.00,K)]
cost=sum(p['cost_rs'] for p in P)
d={"city":"Kalyan-Dombivali","projects":P,"reconciled":{"rows":len(P),"cost_rs":cost,"official_total_projects":19,"official_total_cost_rs":12450000000,
"gap_note":f"{len(P)} rows vs 19 official projects; Rs {cost/1e7:.0f} cr summed, all SCP proposals of Rs 100 cr and above (exclude from implemented reconciliation). No implementation-stage project list, SPV report or verifiable news row with cost found in time."},
"source_urls":[L60,L60O],
"tried_not_found":"No SPV website (kdmcsmartcity.in, smartkdmc.in, skdcl.in: no DNS / no Internet Archive PDFs). kdmc.gov.in redirect loop (per earlier note, not retried). SmartNet has no Kalyan_projects.pdf in Internet Archive. HT (PressReader) report of Rs 38 cr Lokgram foot overbridge sanctioned by SKDCL (Jan 2020) returned 403, not used. Scribd copy of SCP (unofficial) not used. CAG: nothing found."}
json.dump(d,open(B+'cities/kalyan-dombivali.json','w'),indent=1,ensure_ascii=False); print(len(P),cost/1e7)
# add Aurangabad SCP rows
f=B+'cities/aurangabad.json'; a=json.load(open(f)); A='Aurangabad Smart City Development Corporation Limited'
add=[scp("SCP ABD: road network including cycle track","Transport",136.30,A),scp("SCP ABD: MIG housing (affordable housing development)","Housing",198.50,A),
scp("SCP pan city: smart street lighting and surveillance","ICT / energy",168.90,A),scp("SCP pan city: smart mobility","Transport",110.20,A)]
a['projects']=[p for p in a['projects'] if p['source_type']!='scp']+add
a['reconciled']['rows']=len(a['projects']); a['reconciled']['cost_rs']=sum(p['cost_rs'] for p in a['projects'] if p['cost_rs'])
a['reconciled']['gap_note']+=" Also added 4 SCP proposal rows (projects of Rs 100 cr and above, Rs 614 cr) flagged 'proposed (SCP)'; exclude them from implemented totals (implemented dashboard rows: 41, Rs 945 cr)."
a['source_urls']+= [L60,L60O]
json.dump(a,open(f,'w'),indent=1,ensure_ascii=False); print(a['reconciled'])
