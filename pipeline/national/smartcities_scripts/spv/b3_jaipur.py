import sys; sys.path.insert(0,'.')
from b3_common import *
sc='https://jscljaipur.in/index.php?option=com_content&view=article&id=7&Itemid=115'
so='https://jscljaipur.in/index.php?option=com_content&view=article&id=13&Itemid=124'
P=[]
def num(s):
    try: return round(float(s.replace(',',''))*1e7)
    except: return None
for r in rows(open(BASE+'/raw/spv_jaipur/completed.html').read()):
    for k in (0,2):
        if len(r)>k+1 and r[k] and not r[k].endswith('Project Name') and re.match(r'^[\d.,]+$',r[k+1] or ''):
            P.append(proj(r[k],sc,cost=num(r[k+1]),status='Completed'))
for r in rows(open(BASE+'/raw/spv_jaipur/ongoing.html').read()):
    if len(r)>=2 and r[0] and not r[0].endswith('Project Name') and re.match(r'^[\d.,]+$',r[1] or ''):
        P.append(proj(r[0],so,cost=num(r[1]),status='Ongoing',agency=(r[2] if len(r)>2 and r[2] else None)))
nc=sum(p['status']=='Completed' for p in P)
write('jaipur',dict(city='Jaipur',slug='jaipur',st_abbr='RJ',spv='Jaipur Smart City Limited',spv_url='https://jscljaipur.in/',projects=P,source_urls=[sc,so],note=f'{nc} completed and {len(P)-nc} ongoing projects from JSCL "Projects Completed" and "Projects Ongoing" tables (work order cost in Rs crore; agency only on ongoing table). Status is the table the row came from; some ongoing titles carry inline notes. No contractor or dates published.'))
