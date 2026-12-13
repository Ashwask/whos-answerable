import sys, glob; sys.path.insert(0,'.')
from b3_common import *
P=[];srcs=['https://maduraicorporation.co.in/madurai-smart-city/']
for f in sorted(glob.glob(BASE+'/raw/spv_madurai/m_*.url'),key=lambda s:int(re.search(r'm_(\d+)',s).group(1))):
    u='https://maduraicorporation.co.in'+open(f).read().strip()
    if 'mullai-periyar' in u: continue  # menu item, not in Smart City listing
    t=open(f[:-4]+'.html').read(); t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    x=clean(re.sub(r'<(/p|br|/h\d|/li|/td|/div|/th)[^>]*>','|',t)); x=re.sub(r'(\s*\|\s*)+','|',x)
    m=re.search(r'Close\|([^|]+)\|Home\|',x)
    if not m: print('skip',u); continue
    title=m.group(1).strip()
    c=re.search(r'Project Cost\s*[-:]\s*Rs\.?\s*([\d.,]+)\s*(Crore|Cr|Lakh)',x,re.I)
    cost=crore(c.group(1)+' '+c.group(2)) if c else None
    s=re.search(r'Project Status\s*[-:]\s*([^|]+)',x,re.I); st=s.group(1).strip() if s else None
    pp=re.search(r'Physical Progress\s*[-:]\s*([\d.]+ ?%)',x,re.I)
    if st and pp: st=f'{st} (physical progress {pp.group(1)})'
    elif pp: st=f'Physical progress {pp.group(1)}'
    P.append(proj(title,u,cost=cost,status=st)); srcs.append(u)
    print(title,'|',cost,'|',st)
write('madurai',dict(city='Madurai',slug='madurai',st_abbr='TN',spv='Madurai Smart City Limited',spv_url=None,projects=P,source_urls=srcs,note=f'maduraismartcity.in now serves an unrelated gambling site, so not used. {len(P)} Smart City project pages from the Madurai Corporation site ("Madurai Smart City" section, posts dated Jan 2025) with cost, physical progress and status where stated. No agency or contractor published.'))
