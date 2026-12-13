import sys, json, docx
sys.path.insert(0, sys.argv[1]); from common import *
F=sys.argv[2]
from docx.table import Table
d=docx.Document(F+'/docs/IN/fc15_vol2.docx')
tb=[Table(ch,d) for ch in d.element.body.iterchildren() if ch.tag.endswith('}tbl')]
def tab(i):
    out={}
    for r in tb[i].rows:
        cells=[]; prev=None
        for c in r.cells:
            if c._tc is prev: continue
            prev=c._tc; cells.append(c.text.strip())
        a=abbr(cells[0],0.85) if cells and cells[0] else None
        if a and a not in out: out[a]=[num(x) for x in cells[1:]]
    return out
Y=["2021-22","2022-23","2023-24","2024-25","2025-26"]
SRC="https://fincomindia.nic.in/asset/doc/commission-reports/15th-FC/digitized/15th FC - Vol II - Digitised.docx"
SRCPDF="https://fincomindia.nic.in/asset/doc/commission-reports/15th-FC/digitized/15th FC - Vol II -PDF.pdf"
t74=tab(71); t75=tab(72); th=tab(78)
hc={"diagnostic_subcentres":tab(79),"diagnostic_phcs":tab(80),"diagnostic_uphcs":tab(81),"block_public_health_units":tab(82),
    "urban_hwcs":tab(83),"buildings_for_buildingless_sc_phc_chc":tab(84),"conversion_rural_phc_sc_to_hwc":tab(86)}
mpc_ua=[]
for r in tb[73].rows[1:]:
    c=[x.text.strip() for x in r.cells]
    if c[0] and not abbr(c[0],0.9): mpc_ua.append({"ua":c[0],"population_mn":num(c[1]),"total_cr":num(c[2]),"swm_sanitation_cr":num(c[3]),"air_quality_cr":num(c[9]) if len(c)>9 else None})
res={}
chk=[]
for a,l,n in STATES:
    if a not in t74:
        res[a]={"st":l,"st_name":n,"recommended":None,"status":"np","note":"UT: not covered by the 15th FC State-wise local body grants (UT local bodies are funded through MHA/Union budget)"}
        continue
    v=t74[a]; m=t75[a]; h=th.get(a)
    rec={"unit":"Rs crore","years":{}}
    for i,y in enumerate(Y):
        rlb=v[2*i]; ulb=v[2*i+1]
        e={"rlb_total":rlb,"rlb_basic_untied_40pct":round(rlb*0.4,1),"rlb_tied_60pct":round(rlb*0.6,1),
           "ulb_total":ulb,"ulb_million_plus_mcf":m[i],"ulb_non_million_plus":m[6+i],
           "ulb_nmp_basic_untied_40pct":round(m[6+i]*0.4,1),"ulb_nmp_tied_60pct":round(m[6+i]*0.6,1)}
        if h: e["health_total"]=h[i]
        rec["years"][y]=e
        if abs(m[i]+m[6+i]-ulb)>2: chk.append((a,y,"ulb split",m[i],m[6+i],ulb))
    rec["total_2021_26"]={"rlb":v[10],"ulb":v[11],"ulb_million_plus_mcf":m[5],"ulb_non_million_plus":m[11],"health":h[5] if h else None,
        "local_bodies_incl_health":v[10]+v[11]+(h[5] if h else 0)}
    rec["health_components_total"]={k:(t[a][5] if a in t else None) for k,t in hc.items()}
    rec["mpc_uas"]=[u for u in mpc_ua if False]
    rec["source"]={"rlb_ulb":SRC+"#Annex 7.4","ulb_split":SRC+"#Annex 7.5","health":SRC+"#Annex 7.10","pdf":SRCPDF}
    rec["derived_note"]="basic/tied split computed from the report's fixed ratio (40 per cent untied, 60 per cent tied for RLB and for non-Million-Plus ULB, Vol I paras 7.62 and 7.128); not a separate published table"
    res[a]={"st":l,"st_name":n,"recommended":rec,"status":"official"}
print("states",len([a for a in res if res[a]['status']=='official']),"checks",chk)
json.dump({"res":res,"mpc_ua_partial":mpc_ua},open(F+'/raw/fc15_rec.json','w'))
