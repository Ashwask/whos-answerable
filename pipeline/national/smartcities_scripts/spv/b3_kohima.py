import sys; sys.path.insert(0,'.')
from b3_common import *
src='https://www.kohimasmartcity.com/projects'
L=[("CITY BEAUTIFICATION","In Progress","NOV 2021"),("MLCP (Multi Level Car Parkings)","Completed",None),("KMC/KSCDL OFFICE","Completed",None),("KOHIMA WIFI Phase-1","Completed",None),("KOHIMA ICCC","Completed",None),("CAPITAL CULTURAL HALL","Completed",None),("CITY CENTER","Ongoing",None),("KHOUCHIEZIE KOHIMA LOCAL GROUND","Ongoing",None),("WALKING PLAZA","Completed",None),("Walkway (Old NST to Razhu Point), applied under Externally Aided Projects",None,None)]
P=[proj(a,src,status=b,completion=c) for a,b,c in L]
write('kohima',dict(city='Kohima',slug='kohima',st_abbr='NL',spv='Kohima Smart City Development Limited',spv_url='https://www.kohimasmartcity.com/',projects=P,source_urls=[src],note='10 project cards from the KSCDL Projects page with status labels (some look dated, e.g. a Nov 2021 target). No cost, agency or contractor on the page; no as-of date stated, so fetch date used.'))
