import sys; sys.path.insert(0,'.')
from b3_common import *
P=[];seen=set();srcs=['https://www.smartcitybhubaneswar.gov.in/project-list']
for i in range(1,21):
    t=open(BASE+f'/raw/spv_bhubaneswar/d{i}.html').read()
    u=open(BASE+f'/raw/spv_bhubaneswar/d{i}.url').read().strip()
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    x=clean(re.sub(r'<(/p|br|/h\d|/li|/td|/div|/th)[^>]*>','|',t)); x=re.sub(r'(\s*\|\s*)+','|',x)
    m=re.search(r'Library\|--> ([^|]+)\|',x)
    if not m: continue
    title=m.group(1).strip()
    if title.lower() in seen: continue
    seen.add(title.lower())
    st=re.search(r'Present Status:?\|([^|]+)',x); st=st.group(1).strip() if st else None
    if st and (st.endswith(':-') or len(st)>220): st=st.split('. ')[0][:220] if not st.endswith(':-') else None
    ag=re.search(r'Implementing Agency\|([^|]+)',x); ag=ag.group(1).strip() if ag else None
    cost=None; c=re.search(r'total cost of the project is Rs\.? ?([\d.]+) ?crore',x,re.I)
    if c: cost=round(float(c.group(1))*1e7)
    agency=contractor=None
    if ag:
        if re.search(r'Smart City Limited|Municipal Corporation',ag): agency=ag
        elif re.match(r'Shri ',ag): pass
        else: contractor=ag
    P.append(proj(title,u,cost=cost,status=st,agency=agency,contractor=contractor)); srcs.append(u)
    print(title,'|',cost,'|',agency,'|',contractor,'|',(st or '')[:70])
write('bhubaneswar',dict(city='Bhubaneswar',slug='bhubaneswar',st_abbr='OD',spv='Bhubaneswar Smart City Limited',spv_url='https://www.smartcitybhubaneswar.gov.in/',projects=P,source_urls=srcs,note=f'{len(P)} project detail pages linked from the BSCL project list. "Present Status" is free text (some clearly dated around 2018); "Implementing Agency" field split into agency (BSCL/BMC) or contractor (firms); two entries naming individuals left null. Cost only where the page states it.'))
