import sys; sys.path.insert(0,'.')
from b3_common import *
src='https://pmidc.punjab.gov.in/?p=13398'
t=open(BASE+'/raw/spv_pmidc/p13398.html').read(); t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
x=clean(re.sub(r'<[^>]+>','|',t)); x=re.sub(r'(\s*\|\s*)+','|',x)
k=x.find('SULTANPURLODHI SMART CITY|AMRITSAR SMART CITY|')+len('SULTANPURLODHI SMART CITY|')
secs={'AMRITSAR':x[k:x.find('Smart City Proposal Amritsar',k)],
      'JALANDHAR':x[x.find('JALANDHAR SMART CITY|',k):x.find('Smart City Proposal Jalandhar',k)],
      'LUDHIANA':x[x.find('LUDHIANA SMART CITY|',k):x.find('Ludhiana Smart City Proposal',k)]}
iccc=re.search(r'Ludhiana \(Rs\.([\d.]+) Cr\.\), Amritsar \(Rs\.([\d.]+) Cr\.\), Jalandhar \(Rs\.([\d.]+) Cr\.\)',x)
iccc={'LUDHIANA':iccc.group(1),'AMRITSAR':iccc.group(2),'JALANDHAR':iccc.group(3)}
meta={'AMRITSAR':('Amritsar','amritsar','Amritsar Smart City Limited'),'JALANDHAR':('Jalandhar','jalandhar','Jalandhar Smart City Limited'),'LUDHIANA':('Ludhiana','ludhiana','Ludhiana Smart City Limited')}
for key,seg in secs.items():
    items=[s for s in seg.split('|') if s and 'SMART CITY' not in s]
    merged=[]
    for it in items:
        if it.startswith('(') and merged: merged[-1]+=' '+it
        else: merged.append(it)
    P=[]
    for it in merged:
        m=re.findall(r'Rs\. ?([\d.]+) ?Cr',it)
        cost=round(float(m[0])*1e7) if len(m)==1 else None
        P.append(proj(it,src,cost=cost,as_of='2023-05-16'))
    P.append(proj('Integrated Command and Control Centre (ICCC)',src,cost=round(float(iccc[key])*1e7),status='Soft launch inaugurated August 2022',as_of='2023-05-16'))
    c,s,n=meta[key]
    for p in P: print(s,'|',p['title'][:90],'|',p['cost_rs'])
    write(s,dict(city=c,slug=s,st_abbr='PB',spv=n,spv_url=None,projects=P,source_urls=[src,'https://pmidc.punjab.gov.in/wp-content/uploads/2016/12/'+{'amritsar':'ASR','jalandhar':'JLD-1','ludhiana':'LDH'}[s]+'.pdf'],note=f'No working SPV website found. {len(P)} major projects with costs listed by PMIDC (Punjab Municipal Infrastructure Development Company, state urban dept) on its Smart Cities Mission page (page dated 2023-05-16). Where an item names two costs (convergence or two components), cost_rs is null. The linked SCP "Projects (PAN CITY & ABD)" PDF holds only financing components, not projects.'))
