import sys, os
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
C = {
"pune": ("Pune","MH","Pune Smart City Development Corporation Limited","https://punesmartcity.in",["https://punesmartcity.in","https://opendata.pmc.gov.in/pmc-reports"],"SPV site punesmartcity.in fails TLS verification (self-signed certificate in chain) and plain HTTP timed out; PMC open data portal reports page listed no PSCDCL project file; smartnet.niua.org timed out."),
"aurangabad": ("Aurangabad","MH","Aurangabad Smart City Development Corporation Limited",None,["https://aurangabadsmartcity.in"],"aurangabadsmartcity.in fails TLS certificate verification and plain HTTP timed out; no other official project list located in time."),
"pimpri-chinchwad": ("Pimpri-Chinchwad","MH","Pimpri Chinchwad Smart City Limited",None,["https://www.pcmcindia.gov.in/smart-cities-mission","https://www.smartpcmc.org"],"PCMC smart city page links only the 2017 proposal and guidelines; the linked SPV site smartpcmc.org fails TLS verification and HTTP timed out; the PCMC open data catalog API returned zero catalogs; smartnet.niua.org timed out."),
"sagar": ("Sagar","MP","Sagar Smart City Limited",None,["https://sagarsmartcity.org"],"sagarsmartcity.org resolves but the TLS handshake fails; sagarsmartcity.in does not resolve; no other official project list located in time."),
"satna": ("Satna","MP","Satna Smart City Development Limited",None,["https://satnasmartcity.org"],"No reachable SPV website found (satnasmartcity.org TLS error, .in variants do not resolve); smartnet.niua.org documents timed out."),
"kochi": ("Kochi","KL","Cochin Smart Mission Limited",None,["https://csml.co.in","https://kochicorporation.lsgkerala.gov.in/en/cochin-smart-mission-limited/401"],"SPV site csml.co.in does not resolve (CSML reported winding down); Kochi Corporation page gives only office details; a Lok Sabha answer on Kochi project status (AU1060, Feb 2024) exists but eparlib was unreachable; smartnet.niua.org timed out."),
"kavaratti": ("Kavaratti","LD","Kavaratti Smart City Limited",None,["https://smartnet.niua.org/sites/default/files/resources/annexure_kavaratti_0.pdf"],"No SPV website found; the Smart City Proposal annexure on smartnet.niua.org timed out on every attempt."),
"imphal": ("Imphal","MN","Imphal Smart City Limited",None,["https://imphalsmartcitylimited.com/Ongoing_Projects.aspx","https://smartnet.niua.org/sites/default/files/resources/Imphal_projects.pdf"],"Former SPV site imphalsmartcitylimited.com now returns 404 (Ongoing_Projects page included); imphalsmartcity.in is a park ticketing site; smartnet.niua.org project PDF timed out."),
"shillong": ("Shillong","ML","Shillong Smart City Limited",None,["https://meghalaya.gov.in"],"No SPV website found (shillongsmartcity.in/.org/.com and smartcity.meghalaya.gov.in do not resolve); only individual tenders on meghalaya.gov.in located."),
"solapur": ("Solapur","MH","Solapur City Development Corporation Limited",None,["https://smartnet.niua.org/sites/default/files/resources/Solapur_projects.pdf"],"No reachable SPV website found (solapurscdcl.in/.com, scdcl.in do not resolve); the Smart City Proposal project list on smartnet.niua.org timed out."),
"kalyan-dombivali": ("Kalyan-Dombivali","MH","Smart Kalyan Dombivli Development Corporation Limited",None,["https://kdmc.gov.in/CitizenHome.html"],"No SPV website found (kdmcsmartcity.in does not resolve); kdmc.gov.in redirects in a loop (CitizenHome.html); smartnet.niua.org and Lok Sabha archive (eparlib) timed out."),
}
only = sys.argv[1:]
for slug,(city,st,spv,url,srcs,note) in C.items():
    if only and slug not in only: continue
    p = os.path.join(BASE,"spv",slug+".json")
    if os.path.exists(p) and not only: continue
    write(city,slug,st,spv,url,[],srcs,note)
