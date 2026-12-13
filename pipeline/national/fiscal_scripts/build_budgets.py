import sys, json, re, glob, os
sys.path.insert(0, sys.argv[1]); from common import *; from prs_tables import tables
F=sys.argv[2]
HEADS={"roads_bridges":r"roads? and bridges","water_supply_sanitation":r"water supply(,)? (and )?sanitation","urban_development":r"^urban development",
 "rural_development":r"^rural development","panchayati_raj":r"panchayat","transport":r"^transport$","total_expenditure":r"^total expenditure$","net_expenditure":r"^net expenditure( \(e\)| \(4\+5\+6\))?$","capital_outlay":r"^(5\. )?capital outlay$"}
man={(m['st'],m['fy']):m for m in json.load(open(F+'/raw/prs_manifest.json'))}
def colmap(hdr):
    out=[]
    for h in hdr:
        h=h.replace('–','-')
        m=re.search(r'(\d{4}-\d{2})\s*(Actuals?|BE|RE|Budgeted|Budget Estimates?|Revised Estimates?|Revised)',h,re.I)
        if m:
            k=m.group(2).upper()[:2]; k={'AC':'actual','BE':'be','RE':'re','BU':'be'}.get(k,k.lower())
            out.append((m.group(1),k))
        else: out.append(None)
    return out
res={}; prov=[]
for fn in sorted(glob.glob(F+'/raw/prs/*_20*.html')):
    a,fy=os.path.basename(fn)[:-5].split('_')
    t=open(fn,encoding='utf8',errors='replace').read()
    for pre,rows in tables(t):
        if not rows: continue
        hi=next((i for i,r in enumerate(rows[:3]) if sum(1 for c in colmap(r) if c)>=2),None)
        if hi is None: continue
        cm=colmap(rows[hi]); tname=re.search(r'Table \d+:[^.]*$',pre); tname=tname.group(0).strip() if tname else pre[-80:]
        if re.search(r'Annexure|other states|state-wise|States',tname) and 'Allocation towards' not in tname: 
            if not re.search(r'Table \d+: (Budget|Expenditure|Sector|Allocation|Overview)',tname): continue
        for r in rows[hi+1:]:
            if not r: continue
            lab=re.sub(r'^of which\s+','',r[0].strip(),flags=re.I).strip()
            for h,pat in HEADS.items():
                if re.search(pat,lab,re.I):
                    for j,c in enumerate(cm):
                        if c and j<len(r):
                            if '%' in r[j]: continue
                            v=num(r[j])
                            if v is None: continue
                            yfy,kind=c
                            slot=res.setdefault(a,{}).setdefault(yfy,{}).setdefault(h,{})
                            srcp=man.get((a,fy),{}).get('page')
                            if kind in slot and slot[kind]['value']!=v:
                                prov.append({"st":a,"fy":yfy,"head":h,"kind":kind,"a":slot[kind],"b":{"value":v,"source":srcp,"table":tname,"label":lab}})
                                continue
                            slot.setdefault(kind,{"value":v,"source":srcp,"table":tname,"label":lab})
                    break
# Puducherry: PRS page is PDF-only; values read from the PDF text layer (Tables 1, 2, 4 and Annexure 2)
PYS="https://prsindia.org/files/budget/budget_state/puducherry/2026/Puducherry_Budget_%20Analysis_2026-27.pdf"
def py(fy,h,k,v,t): res.setdefault("PY",{}).setdefault(fy,{}).setdefault(h,{})[k]={"value":v,"source":PYS,"table":t,"label":h}
for h,vals,t in [("total_expenditure",[12308,13600,14100,14300],"Table 1"),("net_expenditure",[11365,12601,13099,13249],"Table 1"),("capital_outlay",[447,976,1083,1134],"Table 2"),
                 ("urban_development",[561,356,369,376],"Table 4"),("transport",[226,352,422,360],"Table 4"),("water_supply_sanitation",[188,228,224,205],"Table 4")]:
    py("2024-25",h,"actual",vals[0],t); py("2025-26",h,"be",vals[1],t); py("2025-26",h,"re",vals[2],t); py("2026-27",h,"be",vals[3],t)
for h,be,ac in [("rural_development",107,57),("transport",267,226),("roads_bridges",216,169),("water_supply_sanitation",219,188),("urban_development",445,561),("net_expenditure",11747,11365),("capital_outlay",776,447)]:
    py("2024-25",h,"be",be,"Annexure 2"); py("2024-25",h,"actual",ac,"Annexure 2")
json.dump({"res":res,"conflicts":prov},open(F+'/raw/budgets_parsed.json','w'))
print(len(res), "conflicts",len(prov))
