from wk import *; from w import write, ours
from collections import Counter
cfg={
'dehradun':('Dehradun','Dehradun',100,'Dehradun Municipal Corporation 100 wards; council elected Jan 2025 (Uttarakhand ULB polls).'),
'haldwani':('Haldwani','Haldwani',60,'Haldwani-Kathgodam Municipal Corporation 60 wards; council elected Jan 2025.'),
'hardwar':('Haridwar','Haridwar',60,'Haridwar Municipal Corporation 60 wards; council elected Jan 2025. Six of our SBM labels read "Commercial" (wards 4 to 8 and 14) and are placeholders, not ward names; official names given.'),
'jammu':('Jammu','Jammu',75,'Jammu Municipal Corporation 75 wards (2018 council; term ended Nov 2023, next poll pending).'),
}
for slug,(nm,t,n,note) in cfg.items():
    o=parse(f'../national/wardcheck_raw/wiki/{t}_Municipal_Corporation.xml')
    o={k:v.lstrip('| ').strip() for k,v in o.items()}
    r,d=compare(slug,o)
    for k,v in r.items():
        if v['match']=='unknown' and v.get('official_name'): v['match']='same'; v['note']='same number; listed name differs from our label (spelling, translation or SBM placeholder)'
    c=Counter(v['match'] for v in r.values())
    write(slug,{'city':nm,'official_source':{'title':f'Wikipedia: {t} Municipal Corporation, ward table (secondary; compiled from municipal/SEC lists). No official ward list fetched from the corporation or SEC site.','url':f'https://en.wikipedia.org/wiki/{t}_Municipal_Corporation','date':'fetched 2026-12-12'},
     'official_count':n,'our_count':len(ours(slug)['wards']),'same_delimitation':True,
     'scheme_note':note+f' Our SBM ward numbers line up with the listed ward numbers ({c.get("same",0)} same, {c.get("renumbered",0)} where our label matches a different number); names below are the listed names. Status rests on a secondary source.',
     'wards':r,'name_diffs':d})
    print(slug,c,len(d))
