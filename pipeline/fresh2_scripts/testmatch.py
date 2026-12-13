import json,sys
sys.path.insert(0,'/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/fresh2_scripts')
from lgdmatch import M
m=M(); R='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/fresh2/_dl/raw/'
for f,sk,dk in [('pmgsy.json','STATE_NAME','DISTRICT_NAME'),('ihhl.json','StateName','DistrictName'),('sbm_gp.json','statename','districtname')]:
    recs=json.load(open(R+f))['records']; pairs=sorted({(r[sk],r[dk]) for r in recs})
    res=[(p,)+m.match(*p) for p in pairs]
    from collections import Counter
    print(f,len(pairs),Counter(x[2] for x in res))
    for p,hit,how in res:
        if how!='exact': print('  ',how,p,'->',hit[1] if hit else None)
