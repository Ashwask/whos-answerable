import sys,os; sys.path.insert(0,'.')
from c20 import *
R=[
("Thoothukudi","thoothukudi","TN",None,None,[],"Probed thoothukudismartcity.in and smartcitythoothukudi.in: no response (connection failed or timed out). No official project list found within the time budget."),
("Tiruchirappalli","tiruchirappalli","TN",None,None,["https://www.trichycorporation.gov.in/"],"trichysmartcity.in and trichysmartcity.com did not respond; Tiruchirappalli Corporation homepage only links to the national Smart Cities Mission portal (skipped per brief). Corporation budget PDFs may hold a Smart City section but were not parsed in the time budget."),
("Tirunelveli","tirunelveli","TN",None,None,["https://tirunelvelismartcity.in/"],"tirunelvelismartcity.in now serves an unrelated online gambling page (domain no longer official), so nothing was taken from it. No other official list found in the time budget."),
("Tiruppur","tiruppur","TN",None,None,[],"tiruppursmartcity.in did not respond and tiruppursmartcity.com returned 404. No official project list found within the time budget."),
("Vellore","vellore","TN",None,None,["https://velloresmartcity.com/"],"velloresmartcity.in did not respond; velloresmartcity.com is a bare JavaScript app shell that could not be confirmed as official, so nothing was taken from it."),
("Greater Warangal","greater-warangal","TS",None,None,["https://warangalsmartcity.in/"],"warangalsmartcity.in is a placeholder website builder page with no project content and no sign of being official; gwmc.gov.in loads but no Smart City project list was located in the time budget."),
("Karimnagar","karimnagar","TS",None,None,[],"karimnagarsmartcity.in (with and without www) and karimnagarsmartcity.com did not respond. No official project list found within the time budget."),
("Aligarh","aligarh","UP",None,None,[],"aligarhsmartcity.in and aligarhsmartcity.org did not respond and web search found no official SPV website. Rajya Sabha annexures give only city totals, not a project list."),
("Jhansi","jhansi","UP",None,None,[],"jhansismartcity.in and jhansismartcity.org did not respond and web search found no official SPV website. Not reached further within the time budget."),
("Kanpur","kanpur","UP",None,"https://kanpursmartcity.org/",["https://kanpursmartcity.org/completed-project"],"kanpursmartcity.org has a completed-project page but its TLS certificate has expired (fetch refused with verification on), so it was recorded and skipped per the rules."),
("Moradabad","moradabad","UP",None,None,["https://moradabadsmartcity.org/"],"moradabadsmartcity.org returned HTTP 403, so collection stopped per the rules; moradabadsmartcity.in did not respond."),
("Prayagraj","prayagraj","UP",None,None,["https://prayagrajdivision.nic.in/?p=7215"],"prayagrajsmartcity.org and prayagrajsmartcity.in did not respond and allahabadmc.gov.in timed out. The Prayagraj Division page describes the SPV but has no project list."),
("Dehradun","dehradun","UK",None,"http://smartcitydehradun.uk.gov.in/dscl/CitizenHome.html",[],"smartcitydehradun.uk.gov.in redirects to an http CitizenHome page that timed out on fetch. A CAG performance audit on Uttarakhand smart cities (2025) exists and was not parsed in the time budget."),
("New Town Kolkata","new-town-kolkata","WB",None,None,["https://nkdamar.org/"],"nkgsccl.in did not respond; the NKDA site (nkdamar.org) carries tenders but no Smart City SPV project list was found. Only a dated Smart City Proposal list on a non-official host turned up."),
]
for c,s,st,spv,url,src,note in R:
    if os.path.exists(os.path.join(OUT,s+'.json')): print('skip',s); continue
    write(c,s,st,spv,url,[],src,note)
