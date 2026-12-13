import json
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/more/cities/'
PIB='https://static.pib.gov.in/WriteReadData/specificdocs/documents/2024/aug/doc202481363101.pdf'
PIBN="PIB Aug 2024 annexure 'Smart Classes and Digital Libraries under SCM: city-wise details of completed projects' (Annexure-I to a Parliament reply); cost in Rs crore."
def row(**k):
    base={"title":None,"sector":None,"cost_rs":None,"status":None,"agency":None,"contractor":None,"start":None,"completion":None,"source":None,"source_type":None,"evidence":None,"as_of":None,"also_in":[],"note":None}
    base.update(k); return base
def fin(d,extra_src,extra_tried):
    P=d['projects']; d['reconciled']['rows']=len(P); d['reconciled']['cost_rs']=sum(p['cost_rs'] for p in P if p['cost_rs'])
    for u in extra_src:
        if u not in d['source_urls']: d['source_urls'].append(u)
    d['tried_not_found']+=" "+extra_tried
# PCMC
f=B+'pimpri-chinchwad.json'; d=json.load(open(f)); A='Pimpri Chinchwad Smart City Limited'
SCP=d['projects'][0]['source']
d['projects']+= [row(title="Municipal E-Classrooms",sector="Education",cost_rs=round(45.87e7),status="completed",agency=A,source=PIB,source_type="pib",evidence="official",as_of="2024-08",note=PIBN),
 row(title="3,300 CCTV cameras across Pimpri-Chinchwad Police Commissionerate area (incl. Hinjewadi IT park)",sector="ICT / safety",cost_rs=300*10**7,status="approved by board (planned, 1 year)",agency=A+" and PCMC",source="https://smartcity.eletsonline.com/?p=14341",source_type="news",evidence="reported",as_of="2019-07-26",also_in=[SCP],note="Elets Smart City, 26 Jul 2019: about Rs 300 cr shared by Centre, State and PCMC; approved at Smart City board meeting. Probably within the Tech Mahindra ICT package (Rs 500 cr, Dec 2019) and SCP pan city packages P1 to P3; kept separate because the scopes are not stated as identical, so the cost sum double counts here.")]
fin(d,[PIB,"https://smartcity.eletsonline.com/?p=14341"],"Second pass: news searches (IE, TOI, FPJ, Lokmat, Punekar News, Navbharat) found no further itemised PCSCL project costs; Navbharat Live 17 Mar 2026 reports 5,375 CCTV cameras, ICCC at about 40% capacity and SPV closure on 31 Mar 2026 but no per-project costs. Lokmat Times copy of Tech Mahindra story 403.")
d['reconciled']['gap_note']=f"{len(d['projects'])} rows vs 25 official. Implementation rows: Tech Mahindra ICT award Rs 500 cr (reported), E-Classrooms Rs 45.87 cr completed (PIB, official), 3,300 CCTV Rs 300 cr board approval (reported, likely overlaps the Tech Mahindra package). The other 12 rows are SCP package proposals (Rs 1,149 cr), to be excluded. Implemented-row sum Rs 846 cr, or Rs 546 cr without the probable CCTV overlap, vs Rs 1,304 cr official."
json.dump(d,open(f,'w'),indent=1,ensure_ascii=False)
# Solapur
f=B+'solapur.json'; d=json.load(open(f)); A='Solapur City Development Corporation Limited'; SCP=d['projects'][0]['source']
T2='https://web.archive.org/web/20240701093810/https://smartnet.niua.org/sites/default/files/td_10km_road.pdf'
T5='https://web.archive.org/web/20240626093405/https://smartnet.niua.org/sites/default/files/tdhutatma.pdf'
T6='https://web.archive.org/web/20240806174149/https://smartnet.niua.org/sites/default/files/TDDevelopmentofSmartRoad%5B1%5D_0.pdf'
TN="SCDCL tender document on SmartNet (Internet Archive copy); estimated cost as published, not awarded value."
d['projects']+= [row(title="Smart classrooms: civil and electrical work of 20 smart classrooms in Municipal Corporation schools",sector="Education",cost_rs=round(0.11e7),status="completed",agency=A,source=PIB,source_type="pib",evidence="official",as_of="2024-08",note=PIBN),
 row(title="Procurement, construction and maintenance of Solapur priority roads package (9 m to 24 m wide, about 10.8 km roads, footpaths, junctions, utilities), Tender No 2018-19/09",sector="Transport",cost_rs=877364569,status="tendered",agency=A,start="2018-08-24",source=T2,source_type="tender",evidence="official",as_of="2018-08-24",also_in=[SCP],note=TN+" Part of SCP ABD head 'NMT, redesigning of 126 km street sections' (Rs 268 cr). Bids on mahatenders.gov.in 24 Aug to 17 Sep 2018."),
 row(title="Development of Smart Road Project (Phase 2), Solapur",sector="Transport",cost_rs=209724760,status="tendered",agency=A,source=T6,source_type="tender",evidence="official",as_of=None,also_in=[SCP],note=TN+" Execution period 15 months. Part of SCP ABD street redesign head."),
 row(title="Proposed development of Hutatma Garden at Lucky Chowk, Solapur",sector="Public spaces",cost_rs=15739391,status="tendered",agency=A,start="2018-03-15",source=T5,source_type="tender",evidence="official",as_of="2018-03-15",also_in=[SCP],note=TN+" Part of SCP head 'efficient use of public spaces' (parks and gardens, Rs 94 cr).")]
fin(d,[PIB,T2,T5,T6],"Second pass: SmartNet tender docs TD Solapur, td_department_garden and the H.D. High School road tender are 404 in the Archive; tdlaxmimarket1 truncated at 1 MB. Allied Digital Rs 49 cr Solapur Safe City LoI (Business Standard 403, IIFL 410) not verified and not clearly SCM. No TOI/Lokmat/IE itemised Solapur Smart City costs found.")
d['reconciled']['gap_note']=f"{len(d['projects'])} rows vs 49 official. Implementation-stage rows: ABD water and sewerage Rs 244 cr (reported), priority roads tender Rs 87.74 cr, Smart Road Phase 2 tender Rs 20.97 cr, Hutatma Garden tender Rs 1.57 cr, smart classrooms Rs 0.11 cr (PIB, completed); sum Rs 354 cr vs Rs 1,587 cr official. 14 SCP head rows (Rs 2,247 cr) to be excluded; tender rows overlap SCP heads (SCP URL in also_in)."
json.dump(d,open(f,'w'),indent=1,ensure_ascii=False)
# KDMC
f=B+'kalyan-dombivali.json'; d=json.load(open(f))
fin(d,["https://web.archive.org/cdx/search/cdx?url=kdmc.gov.in&matchType=domain"],"Second pass: Internet Archive holds SKDCL board meeting agendas, minutes and resolutions (meetings 1 to 12), tender docs (ICCC, ITMS, e-gov, GIS) and orders under kdmc.gov.in/RtsPortal/scm/, but every copy tried (12/res, 12/minutes, 12/agenda, 11/res, TD_ICCC) returns truncated at 1 MB and cannot be parsed; SKDCL_RTI.pdf is a scanned image with no text. PIB Aug 2024 smart class annex has no Kalyan-Dombivali entry. SATIS (Kalyan station) news (MumbaiLive) names KDMC not SKDCL and gives no cost; Rs 576 cr SATIS and Kinjal Group only in a real-estate trade site; ABM Knowledgeware Rs 27.61 cr SKDCL smart governance award seen only in search snippets (MarketScreener empty, Value Research 403, company page empty), not used; HT Rs 38 cr Lokgram FOB (PressReader 403) not used. Net: no implementation row could be verified.")
json.dump(d,open(f,'w'),indent=1,ensure_ascii=False)
for s in ['kalyan-dombivali','pimpri-chinchwad','solapur']:
    t=open(B+s+'.json').read(); d=json.loads(t)
    print(s,d['reconciled']['rows'],sum(1 for p in d['projects'] if p['cost_rs']),d['reconciled']['cost_rs']/1e7,'DASH' if ('—' in t or '–' in t) else 'ok')
