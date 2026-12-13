import json
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/more/'
SCP='https://www.pcmcindia.gov.in/pdf/Proposal_31%20March%202017.pdf'
TM='https://www.techmahindra.com/insights/news/tech-mahindra-bags-inr-500-crore-smart-city-project-pimpri-chinchwad-municipal-corporation/'
A='Pimpri Chinchwad Smart City Limited'
rows=[("ABD A1: Connected Streets (Pimple Saudagar and Pimple Gurav)","Transport / streets",361.6),("ABD A2: Connected Parks","Open spaces",92.8),
("ABD A3: Connected Systems","Utilities",58.0),("ABD A4: Connected People","Social infrastructure",53.0),
("Pan city P1: Intelligence (live data capture)","ICT",194.1),("Pan city P2: Communication","ICT",40.0),("Pan city P3: Response","ICT",148.0),
("Pan city P4: Outdoor package","ICT / public spaces",54.0),("Pan city P5: Transit package","Transport",67.0),
("Pan city P6: Business and employment package","Economy",12.0),("Pan city P7: Social package","Social infrastructure",14.0),("Consulting","Others",54.7)]
P=[]
for t,s,c in rows:
    P.append({"title":t,"sector":s,"cost_rs":round(c*1e7),"status":"proposed (SCP)","agency":A,"contractor":None,"start":None,"completion":None,"source":SCP,"source_type":"scp","evidence":"official","as_of":"2017-03-31","also_in":[],"note":"Package-level capex (Rs crore) from the SCP finance table in PCMC's 'Proposal 31 March 2017' presentation on pcmcindia.gov.in (grand total Rs 1,149.2 cr incl. consulting). Proposal, not implementation status; individual works within each package are not itemised in this document."})
P.append({"title":"ICT infrastructure package: city network, smart water, smart sewerage, smart traffic, smart parking, smart environment, CCTV surveillance, integrated command and control centre, data centre and DR","sector":"ICT","cost_rs":500*10**7,"status":"awarded","agency":"Pimpri Chinchwad Municipal Corporation (as named in release); budgeted under Smart Cities Mission","contractor":"Tech Mahindra","start":"2019-12","completion":None,"source":TM,"source_type":"news","evidence":"reported","as_of":"2019-12-12","also_in":["https://www.bloombergquint.com/business/tech-mahindra-wins-pimpri-chinchwad-smart-city-project-near-pune"],"note":"Contractor's own press release (12 Dec 2019): INR 500 crore, 1 year implementation plus 5 years O&M, budgeted under Smart Cities Mission. Likely overlaps SCP pan city packages P1 to P3 (Rs 382 cr proposed); not merged because the scopes are not stated as identical."})
cost=sum(p['cost_rs'] for p in P)
d={"city":"Pimpri-Chinchwad","projects":P,"reconciled":{"rows":len(P),"cost_rs":cost,"official_total_projects":25,"official_total_cost_rs":13040000000,
"gap_note":f"{len(P)} rows vs 25 official projects; Rs {cost/1e7:.0f} cr summed, but 12 rows are SCP package proposals (Rs 1,149 cr) and should be excluded from implemented reconciliation; the only implementation row is the Tech Mahindra ICT award (Rs 500 cr, reported, contractor press release), which probably overlaps SCP packages P1 to P3. No project-level list of the 25 GMIS projects found."},
"source_urls":[SCP,"https://www.pcmcindia.gov.in/smart-cities-mission",TM,"https://www.bloombergquint.com/business/tech-mahindra-wins-pimpri-chinchwad-smart-city-project-near-pune","https://web.archive.org/cdx/search/cdx?url=smartpcmc.org&matchType=domain"],
"tried_not_found":"smartpcmc.org fails TLS; its Internet Archive captures hold only an Angular app shell (no project data or PDFs archived). pcmcindia.gov.in smart city page links only the 2017 proposal and guidelines. CAG Report 11 of 2025 Chapter 4 and CAG Maharashtra ULB report 2025 have no PCMC Smart City content. News searches (Indian Express, TOI, Lokmat) returned no itemised project cost list in the time available."}
json.dump(d,open(B+'cities/pimpri-chinchwad.json','w'),indent=1,ensure_ascii=False); print(len(P),cost/1e7)
