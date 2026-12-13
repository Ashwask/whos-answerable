import json, sys
WB = "https://web.archive.org/web/"
S = {
 "wt22": "https://site.bbmp.gov.in/departmentwebsites/Eng/pdf/roles/Salient%20Features%20WHITE%20TOPPING%20Ph-2,%20Pkg-2%20-%20Updated.pdf (read via Wayback snapshot 20250118234412; live BBMP host timed out)",
 "shiv": "https://site.bbmp.gov.in/departmentwebsites/Eng/pdf/roles/shivananda%20circle.pdf (read via Wayback snapshot 20220831190018)",
 "tsure_list": "https://site.bbmp.gov.in/documents/About%20Tensure%20Roads.pdf (read via Wayback snapshot 20250429073357)",
 "cmr": "https://site.bbmp.gov.in/documents/Central%20Major%20Roads-Bangalore.pdf (BBMP FY16-17 programme of works, read via Wayback snapshot 20220828222040)",
 "gnpow": "https://site.bbmp.gov.in/documents/Gandhinagar.pdf (BBMP FY15-16 West zone ward 94 programme of works, read via Wayback snapshot 20220828221340)",
 "spnpow": "https://site.bbmp.gov.in/documents/Sampangiram%20Nagar-east.pdf (BBMP FY16-17 ward 110 programme of works, read via Wayback snapshot 20220828222559)",
 "ani_cholan": "https://thedailyguardian.com/india/accelerate-and-expedite-completion-of-white-topping-works-rajendra-cholan20250923230634-663133/",
 "dh_revanna": "https://www.deccanherald.com/india/karnataka/bengaluru/pothole-free-roads-bbmp-engineers-suspended-for-not-meeting-deadline-1067365.html",
 "udayavani_revanna": "https://english.udayavani.com/article/two-bbmp-engineers-suspended-for-not-meeting-pothole-filling-targets/1188220",
 "dh_gba_wt": "https://www.deccanherald.com/india/karnataka/bengaluru/greater-bengaluru-authority-chief-inspects-white-topping-works-3806512",
 "nk_rcr": "https://newskarnataka.com/bengaluru/race-course-road-traffic-restrictions-for-60-days/24082026/",
 "oi_rcr": "https://www.oneindia.com/bengaluru/bengaluru-race-course-road-traffic-diversion-check-routes-here-8225039.html",
 "dh_sankey": "https://www.deccanherald.com/india/karnataka/bengaluru/how-not-to-plan-flyovers-lessons-from-bengalurus-sankey-project-1189962.html",
 "dh_sankey_bmlta": "https://www.deccanherald.com/india/karnataka/bengaluru/bbmp-submits-documents-on-sankey-road-flyover-to-bmlta-1189743.html",
 "cm_sankey": "https://citizenmatters.in/sankey-road-flyover-three-decades-in-the-making/",
 "dh_shiv_cost": "https://www.deccanherald.com/amp/story/india/karnataka/bengaluru/three-fold-rise-in-cost-of-sivananda-circle-flyover-34-trees-to-be-cut-941043.html",
 "cw_shiv_open": "https://www.constructionworld.in/transport-infrastructure/highways-and-roads-infrastructure/bengaluru--shivananda-steel-flyover-partially-open-/35958",
 "dh_rub": "https://deccanherald.com/india/karnataka/bengaluru/water-under-the-bridge-not-in-monsoon-stricken-railway-underbridges-in-bengaluru-3068476",
 "dh_rain2025": "https://www.deccanherald.com/amp/story/india/karnataka/bengaluru/citizens-battle-rain-chaos-as-bengaluru-sees-flyovers-flooded-underpasses-3709294",
 "dh_bmtc": "https://www.deccanherald.com/content/433451/bmtc-seeks-damages-palike-submerged.html",
 "dh_ministers": "https://www.deccanherald.com/amp/story/india%2Fkarnataka%2Fministers-visit-rain-hit-areas-2517785",
 "dh_cat": "https://www.deccanherald.com/city/cat-stays-transfer-of-bbmp-engineers-indicted-by-panel-780137.html",
 "dh_oct31": "https://www.deccanherald.com/india/karnataka/bengaluru/gbas-five-corporations-intensify-pothole-filling-efforts-in-bengaluru-ahead-of-october-31-deadline-3742122",
 "bpac94": "https://bpac.in/bengaluru-citizen-dashboard/west/gandhi-nagar/",
 "bpac110": "https://bpac.in/bengaluru-citizen-dashboard/east/sampangiramnagar/",
 "oc_gn_sf": "https://data.opencity.in/dataset/7e1d728a-ddf1-46d1-8096-0e6d504922c4/resource/18fe430d-dc7e-4563-9a44-6f59d0166dbf/download/gandhinagar-silent-feature.pdf",
 "oc_bscl": "https://data.opencity.in/dataset/3066b03b-0809-4550-9b04-01bd4824bc1f/resource/1d272e9b-4926-4ffc-836f-01c476ac5022/download/data-for-odp.pdf",
 "oc_art": "https://data.opencity.in/dataset/bbmp-arterial-and-sub-arterial-roads-list/resource/bbmp-arterial-and-sub-arterial-roads-list---2024",
 "oc_wards": "https://data.opencity.in/dataset/gba-wards-delimitation-2025",
 "oc_final_central": "https://data.opencity.in/dataset/gba-wards-delimitation-2025/resource/45c000b0-5f95-47c4-b475-98fb9369b0b2",
 "oc_corr": "https://data.opencity.in/dataset/863209cb-4ced-4f51-b5c5-156939c50922/resource/775deee6-b5bc-448a-9eb7-e990ac009a04/download/9478.pdf",
 "hans_delim": "https://assets.thehansindia.com/karnataka/notification-issued-on-ward-delimitation-in-greater-bengaluru-1011092",
 "dh_369": "https://www.deccanherald.com/india/karnataka/bengaluru/greater-bengaluru-areas-five-corporations-to-have-369-wards-3803924",
}
def src(*k): return [S[x] for x in k]
def W(service, street, contractor, work, value, awarded, due, completed, engineer, issue, tier, sources, status="NF"):
    return dict(service=service, street_ward=street, contractor=contractor, work=work, value=value, awarded=awarded, due=due, completed=completed, status=status, engineer=engineer, issue=issue, evidence_tier=tier, sources=sources)

engineers = [
 dict(name="N S Revanna", post="In-charge Executive Engineer, Gandhinagar division (BBMP)", period="to early Jan 2022", wards="Gandhinagar division (old ward 94 Gandhinagar lies in it per BBMP POW)", event="Suspended by Chief Commissioner Gaurav Gupta for missing pothole-filling target: 67 of 782 potholes (about 9 percent) as of 28 Dec 2021. Deputed from Ports and Inland Water Transport dept.", evidence_tier="Reported", sources=src("dh_revanna","udayavani_revanna")),
 dict(name="Vijay Kumar Haridas", post="Chief Engineer, Bengaluru Central City Corporation", period="Sep 2025", wards="Central City Corporation (covers new wards 4 and 60)", event="Attended commissioner's inspection 23 Sep 2025 ordering Race Course Road pothole repair within two days and Shivananda Circle service-road patchwork.", evidence_tier="Reported", sources=src("ani_cholan")),
 dict(name="Hemalatha", post="Superintending Engineer (Coordination, Project), Bengaluru Central City Corporation", period="Sep 2025", wards="Central City Corporation", event="Same 23 Sep 2025 inspection.", evidence_tier="Reported", sources=src("ani_cholan")),
 dict(name="Rajendra Cholan (IAS, not an engineer)", post="Commissioner, Bengaluru Central City Corporation", period="2025 to at least Nov 2025", wards="Central City Corporation", event="Led 23 Sep 2025 inspection; accompanied GBA Chief Commissioner M Maheshwar Rao on Platform Road, Sheshadripuram white-topping inspection (DH, Nov 2025, known from search snippet only).", evidence_tier="Reported", sources=src("ani_cholan","dh_gba_wt")),
 dict(name="B S Prahlad", post="Engineer-in-Chief / Chief Engineer, Road Infrastructure, BBMP", period="c. 2022 to 2023", wards="City-wide major roads incl. Sankey Road", event="Quoted on Sankey Road widening project (dates to 1984). DH article not opened (403); from search snippet.", evidence_tier="Reported", sources=src("dh_sankey")),
 dict(name="NF (post only)", post="Executive Engineer, Gandhinagar, West Zone (DDO)", period="FY 2015-16", wards="Old ward 94 Gandhinagar (incl. Kumara Park West, Sheshadripuram per POW text)", event="DDO for ward 94 road, footpath, drain, desilting POW items. Officer name not in document.", evidence_tier="Official record", sources=src("gnpow")),
 dict(name="NF (post only)", post="Executive Engineer, Electrical, West Zone (DDO)", period="FY 2015-16", wards="Old ward 94", event="DDO for annual O&M of street lights, ward 94 (Rs 27.85 lakh).", evidence_tier="Official record", sources=src("gnpow")),
 dict(name="NF (post only)", post="Executive Engineer, Shivajinagar, East Zone; AEE MPED Central Zone", period="FY 2016-17", wards="Old ward 110 Sampangiram Nagar", event="DDOs on ward 110 POW (no road/drain items found in that sheet).", evidence_tier="Official record", sources=src("spnpow")),
 dict(name="NF (post only)", post="Executive Engineer, Major Roads, Central Zone; Executive Engineer, Project Central", period="FY 2016-17", wards="Arterial roads city-wide incl. Palace Road; Subedar Chatram Rd RUB Sheshadripuram", event="DDOs for TenderSURE Package-12 and RUB disposal drain.", evidence_tier="Official record", sources=src("cmr")),
 dict(name="NF", post="Ward AE / sub-division AEE for old wards 94, 110, 93 and new wards 4, 60", period="2015 to 2026", wards="all target wards", event="No named AE or AEE found. BBMP West zone engineer list (site.bbmp.gov.in/PDF/West.pdf) unreachable directly and not in Wayback. B.PAC ward pages list no engineers.", evidence_tier="NF", sources=["https://site.bbmp.gov.in/PDF/West.pdf", S["bpac94"], S["bpac110"]]),
]

works = [
 W("Roads (white-topping) + footpath + RCC drain + LED lights", "Sheshadripuram Main Road, VS Raju Road to SC Road (1.368 km); old ward 94 area", "M/s RNS Infrastructure Ltd", "White Topping Phase-2 Package-2 (10 roads, 12.11 km). Scope incl. M40 concrete, cobble footpath 1.5 to 2.5 m with drain, RCC drains both sides, LED lighting. PMC: Manasa Consultants. DLP 24 months, maintenance 36 months.", "Rs 160.62 cr (whole package)", "WO EE/PC-2/WO/06/2018-19 dated 10.12.2018", "09.03.2021 (probable)", "NF", "NF", "Sheet shows 23% physical, 5.2% financial progress (sheet undated; snapshot Jan 2025). Completion of this stretch NF.", "Official record", src("wt22"), status="In progress per sheet"),
 W("Roads (white-topping) + footpath + RCC drain + LED lights", "Race Course Road, Subbanna Circle to Hare Krishna Road (0.480 km)", "M/s RNS Infrastructure Ltd", "Same Phase-2 Package-2", "Rs 160.62 cr (whole package)", "10.12.2018", "09.03.2021 (probable)", "NF", "NF", "As above", "Official record", src("wt22"), status="In progress per sheet"),
 W("Roads (white-topping)", "Race Course Road, Mourya Junction to Hare Krishna Junction (0.940 km); Gandhinagar constituency", "NF", "Comprehensive Development of Roads by Providing White Topping in Gandhinagar Constituency under GoK grants 2023-24 (5.572 km cluster). Salient features reportedly dated 05.11.2024.", "NF", "NF", "NF", "NF", "NF", "Document on OpenCity behind a Cloudflare challenge; details only from search-result snippet, not verified.", "Reported", src("oc_gn_sf")),
 W("Roads (white-topping) + SWD + sewer + utilities", "Race Course Road, Maurya Hotel Jn to Hare Krishna Road Jn", "NF", "GBA white-topping with new stormwater drain, sewage line, utilities; 60-day traffic restriction in four phases", "NF", "NF", "about 60 days from start", "NF", "NF", "Start date conflicts: 24 Aug 2026 (NewsKarnataka) vs 5 Oct 2026 (OneIndia). May be the same 2023-24 GoK package above; not confirmed.", "Reported", src("nk_rcr","oi_rcr"), status="Under way (2026)"),
 W("Roads (TenderSURE / BSCL)", "Race Course Road, Palace Road to Hare Krishna Road (0.66 km), Phase-B", "NF", "Bengaluru Smart City Ltd road", "NF", "NF", "NF", "NF", "NF", "BSCL status table reports 74% physical, 36% financial; undated. File on OpenCity behind challenge; from search snippet only.", "Reported", src("oc_bscl"), status="Work in progress (undated)"),
 W("Grade separator (flyover)", "Shivananda Circle, Race Course Road side to Seshadripuram RUB", "M/s M. Venkata Rao Infra Projects Pvt Ltd (PMC/proof: Infra Support Engineering Consultants)", "Construction of grade separator, 301.36 m revised length", "Rs 19.85 cr original + Rs 19.68 cr additional = Rs 39.54 cr", "30.06.2017 (original); 02.09.2020 (supplementary)", "30.04.2021", "NF (partial opening reported 2022)", "NF", "Delayed by residents' writ petitions; HC interim order 08.01.2018 led to revision; govt approved revised estimate 17.04.2020. 90.47% of original scope as on 30.11.2020. Missed 15 Aug 2022 opening target (reported).", "Official record", src("shiv","dh_shiv_cost","cw_shiv_open"), status="Partially open 2022; full completion NF"),
 W("SWD (disposal drain)", "Railway underpass, Subedar Chatram Road, Sheshadripuram (near old Kino Theatre)", "NF", "Construction of disposal drain, POW 303-17-000001", "Rs 1.75 cr (estimate)", "NF", "NF", "NF", "DDO: Executive Engineer Project Central (name NF)", "POW sanction only; award and completion NF", "Official record", src("cmr"), status="Sanctioned FY16-17"),
 W("Roads (TenderSURE)", "Palace Road (plus K G Road, roads around Kalasipalyam, Malleshwaram Margosa Road)", "NF (a search snippet named Sai Trisha Infra Engineers for 'roads around Palace Road', Rs 25.91 cr; underlying document not located, unverified)", "Comprehensive Development as per TenderSURE, GOK-2016-17-N-RI-SD-Package-12, POW 304-17-000090", "Rs 76.5 cr (estimate, package)", "NF", "NF", "NF", "DDO: Executive Engineer Major Road Central Zone (name NF)", "Contractor for Palace Road unverified", "Official record", src("cmr"), status="Sanctioned FY16-17"),
 W("Roads (TenderSURE proposal)", "Palace Road (Mysore Bank Circle to T Chowdaiah Road Jn, 2.00 km); Race Course Road (Subbanna Circle to Basaveshwara Circle, 1.50 km); Sheshadripuram Main Road (Swastik Circle to Palace Guttahalli, 1.75 km); Sampige Road to Sankey Tank Road (2.50 km)", "NF", "Listed among 50 roads 'proposed to be upgraded to TenderSURE standards as per Hon. Chief Minister's direction'", "NF", "NF", "NF", "NF", "NF", "Proposal list only", "Official record", src("tsure_list"), status="Proposed"),
 W("Roads (asphalting)", "Kumara Park West surrounding area, old ward 94", "NF", "Asphalting to bad reaches, POW 094-16-000021 (Nagarothana)", "Rs 50 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone (name NF)", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Roads (asphalting)", "MLA office road and 2nd Main Seshadripuram, ward 94", "NF", "POW 094-16-000022 (Nagarothana)", "Rs 50 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Roads (asphalting)", "Railway Parallel Road, Nehru Circle to Sankey Road Jn, ward 94", "NF", "Improvements and asphalting, POW 094-16-000023", "Rs 1.20 cr (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Roads (pothole filling)", "Sheshadripuram surrounding area, ward 94", "NF", "POW 094-16-000005", "Rs 5 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Drains (culverts)", "Gandhinagara and Sheshadripuram area, ward 94", "NF", "Improvements to bad culverts, POW 094-16-000006", "Rs 10 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Drains (desilting)", "Sheshadripuram and surrounding area, ward 94", "NF", "Tractor and labour to remove silt and debris, POW 094-16-000017", "Rs 5 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Drains (desilting tertiary)", "Kumar Park street cross roads Block 1 and Block 4, ward 94", "NF", "POW 094-16-000038 and 094-16-000039", "Rs 5 lakh each (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Footpath + drain", "Lakshmi Temple surroundings, Kumara Park West, ward 94", "NF", "POW 094-16-000053 (Mayor's grant)", "Rs 50 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Footpath + drain", "Upper Pipeline surroundings, Kumara Park West, ward 94", "NF", "POW 094-16-000054 (Mayor's grant)", "Rs 50 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Drains + culverts", "Upper Pipeline and Sheshadripuram 1st Main Road junction, ward 94", "NF", "POW 094-16-000056 (Dy Mayor's grant)", "Rs 30 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Footpath", "Link Road, ward 94", "NF", "Improvements to footpath, POW 094-16-000008", "Rs 10 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Streetlights", "Gandhinagara, ward 94", "NF", "Annual operation and maintenance of street lights (package), POW 094-16-000003", "Rs 27.85 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Electrical West Zone (name NF)", "POW only; streetlight O&M contractor NF", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Streetlights (poles)", "Ward 94", "NF", "Supply of electric poles and equipment, POW 094-16-000018", "Rs 10 lakh (estimate)", "NF", "NF", "NF", "DDO: EE Gandhinagar West Zone", "POW only", "Official record", src("gnpow"), status="Sanctioned FY15-16"),
 W("Roads (widening + flyover)", "Sankey Road, 6th Cross to Bhashyam Circle (560 m flyover)", "NF", "Road widening and 4-lane flyover; DPR est. about Rs 60 cr; tenders late 2022; DPR and HC order sent to BMLTA early 2023", "about Rs 60 cr (DPR est.)", "NF", "NF", "NF", "NF", "Reports say project may be dropped / on hold after 2023 govt change; no official status found 2024 to 2026", "Reported", src("cm_sankey","dh_sankey","dh_sankey_bmlta"), status="On hold / dropped (reported, unconfirmed)"),
 W("Roads (white-topping)", "Platform Road, Sheshadripuram", "NF", "White-topping inspected by GBA Chief Commissioner M Maheshwar Rao with Commissioner Rajendra Cholan (Nov 2025)", "NF", "NF", "NF", "NF", "a chief engineer (unnamed in snippet)", "Debris clearance ordered; complaints of slow progress. DH article 403 to fetcher; snippet only.", "Reported", src("dh_gba_wt"), status="In progress Nov 2025"),
]

road_lists = [
 dict(list="BBMP Arterial and Sub-Arterial Roads List 2024 (also List of 80 Arterial, 285 Sub-Arterial)", holder="OpenCity", result="NF: OpenCity is behind a Cloudflare challenge; not opened. Which of the named streets are Road Infrastructure vs ward NF from an official list.", source=S["oc_art"]),
 dict(list="BBMP FY16-17 POW, CE Major Roads / Road Infrastructure", holder="BBMP (archived)", result="Palace Road in RI TenderSURE Package-12 under EE Major Road Central Zone; Subedar Chatram Rd RUB drain under EE Project Central. Implies Palace Road handled by Major Roads/RI in 2016-17.", source=S["cmr"]),
 dict(list="BBMP white-topping Ph-2 Pkg-2 brief", holder="BBMP Projects Central (PC-2)", result="Describes its 10 roads as 'arterial roads which have been maintained by BBMP'; includes Sheshadripuram Main Road and Race Course Road.", source=S["wt22"]),
 dict(list="BBMP ward 94 FY15-16 POW (ward/division)", holder="BBMP West zone", result="Kumara Park West surrounding roads, 2nd Main Seshadripuram, Railway Parallel Road to Sankey Rd Jn, Kumar Park street cross roads handled at ward/division level (EE Gandhinagar).", source=S["gnpow"]),
 dict(list="Not found in any official list opened", holder="", result="Kumara Krupa Road, T Chowdaiah Road, Kumara Park East road: classification NF.", source="NF"),
]

outcomes = [
 dict(type="Flooding spot", location="Seshadripuram railway underbridge near Kino Theatre / Subedar Chatram Road", detail="KSRTC bus submerged; ministers visited; BMTC sought damages from Palike; official quoted saying no proper underground drainage at the bridge. Responsibility split between Railways and BBMP. Dates of individual reports not all confirmed.", evidence_tier="Reported", sources=src("dh_ministers","dh_bmtc","dh_rub")),
 dict(type="Flooding / congestion", location="Shivananda Circle flyover and adjoining railway underpass", detail="2025 rain: bottlenecks 6 to 8 pm; resident says railway underpass floods (DH snippet).", evidence_tier="Reported", sources=src("dh_rain2025")),
 dict(type="Potholes / official direction", location="Race Course Road; Shivananda Circle", detail="23 Sep 2025: BCCC Commissioner ordered pothole repair and patchwork on Race Course Road within two days; Shivananda Circle pothole repair had begun, service roads and gratings to be cleaned. DH later listed Race Course Road among stretches resurfaced before 31 Oct 2025 deadline (snippet). Whether the white-topping contractor bore cost NF.", evidence_tier="Reported", sources=src("ani_cholan","dh_oct31")),
 dict(type="Court order", location="Shivananda Circle grade separator", detail="Residents' writ petitions; Karnataka HC interim order 08.01.2018 led to revised project and HC-appointed committee process for 32 trees (per BBMP brief). Case number NF.", evidence_tier="Official record", sources=src("shiv")),
 dict(type="Court order", location="Sankey Road widening", detail="BBMP sent a High Court order allowing widening to BMLTA in 2023 (reported). Case number NF.", evidence_tier="Reported", sources=src("dh_sankey_bmlta")),
 dict(type="Disciplinary action", location="Gandhinagar division (covers old ward 94)", detail="In-charge EE N S Revanna suspended Jan 2022 for 9% pothole target. Division-wide, not specific to these streets.", evidence_tier="Reported", sources=src("dh_revanna","udayavani_revanna")),
 dict(type="Inquiry finding", location="Gandhinagar (constituency/division) works", detail="Justice Nagamohan Das committee reported substandard works worth Rs 1,530 cr in Malleswaram, Gandhinagar and RR Nagar (works about 10 years before the report); CAT stayed transfer of 25 engineers. Not tied to named streets in this area.", evidence_tier="Reported", sources=src("dh_cat")),
 dict(type="Defect liability / penalties / audit / Lokayukta on these streets", location="all", detail="NF. DLP terms exist for Ph-2 Pkg-2 (24 months DLP, 36 months maintenance) but no DLP repair, penalty, CAG/audit, or Lokayukta item specific to these streets or wards was found.", evidence_tier="NF", sources=src("wt22")),
]

ward_map = {
 "new_2025_gba": {
   "corporation": "Bengaluru Central City Corporation (63 wards)",
   "wards": ["Ward 4 Sampangirama Nagar", "Ward 60 Seshadripuram"],
   "notification": "UDD 289 BBS 2025 dated 19.11.2025, corrigendum dated 01.12.2025 (Annexure-2 English lists ward number, name, areas, boundaries)",
   "official_file_status": "NF from an official host. gba.karnataka.gov.in homepage is a JavaScript app with no linked file found by plain fetch. The notification and corrigendum PDFs are mirrored only on OpenCity, which returns a Cloudflare 'Just a moment' challenge (HTTP 403); not bypassed. Ward numbers/names 4 and 60 are as supplied in the brief; not independently verified.",
   "sources": [S["oc_wards"], S["oc_final_central"], S["oc_corr"], S["hans_delim"], S["dh_369"], "https://gba.karnataka.gov.in/"]
 },
 "old_bbmp_2010_198_wards": {
   "ward_94_Gandhinagar": "West zone, Gandhinagar division and sub-division, Gandhinagar AC 164. BBMP FY15-16 POW for ward 94 names Kumara Park West, Kumar Park street cross roads, Sheshadripuram, 2nd Main Seshadripuram, Sheshadripuram 1st Main, Railway Parallel Road to Sankey Road Jn. Ex-corporator 2015-20: R J Lalitha Rathod (B.PAC). Streetlights 1909 (B.PAC).",
   "ward_110_Sampangiram_Nagar": "East zone, Shivajinagar division, Vasanthnagar sub-division, Shivajinagar AC. Ex-corporator 2015-20: R Vasanth Kumar (B.PAC).",
   "ward_93_Vasanthnagar": "East zone, Shivajinagar division, Vasanthnagar sub-division (zone/division columns from a Wikipedia table citing BBMP ward master; not an official copy).",
   "Kumara_Park_East_Race_Course_Rd_Shivananda_Circle": "Which old ward covered these: NF from an official source.",
   "no_separate_Sheshadripuram_ward_in_2010_list": "No ward named Sheshadripuram appears in the 198-ward list consulted; Sheshadripuram items fall under ward 94 in the BBMP POW.",
   "sources": [S["gnpow"], S["spnpow"], S["bpac94"], S["bpac110"]]
 },
 "bbmp_2023_delimitation": "NF (OpenCity dataset behind challenge)"
}

notes = [
 "site.bbmp.gov.in timed out / refused connections from this environment; official BBMP PDFs were read from Internet Archive Wayback snapshots of the same URLs (snapshot IDs given per source).",
 "OpenCity (data.opencity.in) returned a Cloudflare challenge for every file tried; not bypassed. An attempt to read an archived copy of the OpenCity corrigendum was blocked by the session's permission layer and was not pursued.",
 "Deccan Herald returned HTTP 403 to the fetcher; DH-derived facts come from search-result snippets and are marked Reported. Verify by opening the articles in a browser.",
 "POW (programme of works) rows are sanctioned estimates with a DDO post, not awards or payments; contractor, award, completion are NF for them.",
 "KPPP tender results and BBMP/GBA bill-payment status pages were not queried (portal requires interactive JS/search); no contractor for ward-level asphalting, desilting, or streetlight O&M in these wards found.",
 "No AE or AEE name for old wards 94/110/93 or new wards 4/60 found in any accessible official or news source.",
 "No finding implies wrongdoing by any named person or firm. Suspension and inquiry items are reported administrative actions only.",
 "Possible overlap: the 2026 GBA Race Course Road white-topping (Maurya Jn to Hare Krishna Jn) may be the GoK 2023-24 Gandhinagar constituency package; unconfirmed.",
]

out = dict(engineers=engineers, works=works, road_lists=road_lists, outcomes=outcomes, ward_map=ward_map, notes=notes)
txt = json.dumps(out, indent=1, ensure_ascii=False)
assert "—" not in txt and "–" not in txt
open(sys.argv[1], "w").write(txt)
print(len(engineers), len(works), len(road_lists), len(outcomes))
