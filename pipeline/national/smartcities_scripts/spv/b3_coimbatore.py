import sys; sys.path.insert(0,'.')
from b3_common import *
api='https://api.coimbatoresmartcity.org/api/v1/projects'
d=json.load(open(BASE+'/raw/spv_coimbatore/projects.json'))['data']
P=[]
for p in d:
    if p['pro_heading'].strip()=='Latest Works': continue
    sd=p['pro_start_date']; sd=None if sd.startswith('0000') else sd
    P.append(proj(clean(p['pro_heading']),f"https://coimbatoresmartcity.org/project/{p['pro_id']}",status=p['pro_status'] or None,start=sd))
write('coimbatore',dict(city='Coimbatore',slug='coimbatore',st_abbr='TN',spv='Coimbatore Smart City Limited',spv_url='https://coimbatoresmartcity.org/',projects=P,source_urls=['https://coimbatoresmartcity.org/projects',api],note=f'{len(P)} projects from the public JSON API the CSCL Projects page loads (api.coimbatoresmartcity.org/api/v1/projects). Cost field is "Nil"/"Smart City Project" for all, so null; contractor field holds locations, not firms, so null. Start dates kept as published.'))
