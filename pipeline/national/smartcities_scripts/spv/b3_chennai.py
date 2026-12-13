import sys; sys.path.insert(0,'.')
from b3_common import *
P=[];srcs=[];seen=set()
for a in ['smart-mobility','smart-energy','smart-environment','smart-technology','smart-water']:
    u='https://www.cscl.co.in/focus-areas/'+a; srcs.append(u)
    t=open(BASE+f'/raw/spv_chennai/fa_{a}.html').read()
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    x=clean(re.sub(r'<(/p|br|/h\d|/li|/td|/div|/th)[^>]*>','|',t)); x=re.sub(r'(\s*\|\s*)+','|',x)
    i=x.find('|Projects|Projects|'); j=x.find('|Corporation Office',i)
    seg=x[i+len('|Projects|Projects|'):j].split('|')
    sector=a.replace('-',' ').title()
    for k in range(len(seg)-2):
        if seg[k]==seg[k+1] and seg[k+2]=='Read More' and seg[k].lower() not in seen:
            seen.add(seg[k].lower()); P.append(proj(seg[k],u,sector=sector))
for p in P: print(p['sector'],'|',p['title'])
write('chennai',dict(city='Chennai',slug='chennai',st_abbr='TN',spv='Chennai Smart City Limited',spv_url='https://www.cscl.co.in/',projects=P,source_urls=srcs,note=f'{len(P)} project titles from the five CSCL focus-area pages (sector = focus area). Project pages are descriptive only: no cost, status, agency or contractor published. Publications page has newsletters only, no project list.'))
