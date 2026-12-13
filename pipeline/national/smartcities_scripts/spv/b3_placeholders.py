import sys, os; sys.path.insert(0,'.')
from b3_common import *
C=[
('Aizawl','aizawl','MZ','Aizawl Smart City Limited',None,['https://udpa.mizoram.gov.in/'],'No SPV website found: aizawlsmartcity.in and smartcityaizawl.in do not resolve, mizoram.gov.in subdomains return 404. SmartNet (NIUA) project PDF host refused connection. No official project list reached.'),
('Rourkela','rourkela','OD','Rourkela Smart City Limited',None,['https://cag.gov.in/uploads/download_audit_report/2024/Chapter--3-066e1aa306d49b8.29048384.pdf'],'No SPV website found (guessed domains do not resolve). CAG Odisha audit chapter (2024) on BSCL and RSCL was read but gives audit observations and totals (SCP of 31 projects), not a project-wise list. SmartNet PDF host refused connection.'),
('Ajmer','ajmer','RJ','Ajmer Smart City Limited',None,[],'No SPV website found (ajmersmartcity.in/.org and rajasthan.gov.in subdomains do not resolve). No official project-wise list found via search; SmartNet (NIUA) host refused connection.'),
('Kota','kota','RJ','Kota Smart City Limited',None,[],'No SPV website found (kotasmartcity.in/.org do not resolve). No official project-wise list found via search; SmartNet (NIUA) host refused connection.'),
('Udaipur','udaipur','RJ','Udaipur Smart City Limited','https://www.udaipursmartcity.org/',['https://www.udaipursmartcity.org/Login'],'SPV site udaipursmartcity.org redirects every page to a login screen, so not used (no logins). No other official project-wise list found; SmartNet host refused connection.'),
('Gangtok','gangtok','SK','Gangtok Smart City Development Limited',None,[],'Former SPV domain smartcitygangtok.com now serves an unrelated gambling page, so not used. MoHUA resource PDF redirected without content; SmartNet host refused connection. No official project list reached.'),
('Namchi','namchi','SK','Namchi Smart City Limited',None,[],'No SPV website found (namchismartcity.in/.org do not resolve). No official project-wise list found via search; SmartNet host refused connection.'),
('Salem','salem','TN','Salem Smart City Limited',None,['https://www.salemsmartcity.org/'],'salemsmartcity.org is a client-side app whose only APIs found are complaint endpoints on a bare IP over plain HTTP; no project list exposed. No other official project-wise list found.'),
('Thanjavur','thanjavur','TN','Thanjavur Smart City Limited',None,['https://www.tnurbantree.tn.gov.in/thanjavur/'],'No SPV website found (thanjavursmartcity.in/.org do not resolve). Thanjavur Corporation page on tnurbantree has no smart city section and timed out on scheme pages; SmartNet host refused connection.'),
]
for c,s,st,spv,url,srcs,note in C:
    if os.path.exists(f'{BASE}/spv/{s}.json'): print('exists',s); continue
    write(s,dict(city=c,slug=s,st_abbr=st,spv=spv,spv_url=url,projects=[],source_urls=srcs,note=note))
