import sys; sys.path.insert(0,'.')
from b3_common import *
d=json.load(open(BASE+'/raw/spv_erode/posts.json'))
P=[]
for p in d:
    t=clean(p['title']['rendered'])
    if re.search(r'covid|MCC final',t,re.I): continue
    P.append(proj(t,p['link'],as_of=p['date'][:10]))
write('erode',dict(city='Erode',slug='erode',st_abbr='TN',spv='Erode Smart City Limited',spv_url='https://www.erodesmartcity.org/',projects=P,source_urls=['https://www.erodesmartcity.org/category/successful-projects/','https://www.erodesmartcity.org/wp-json/wp/v2/posts?categories=1'],note=f'{len(P)} project posts in the ESCL "Successful Projects" category (Covid notices and a duplicate post dropped); as_of = post date. Posts are descriptive, no cost, status, agency or contractor fields. No full project list on the site.'))
for p in P: print(p['title'])
