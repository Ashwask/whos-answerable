import sys, re, json
sys.path.insert(0, sys.argv[1])
from common import *
F=sys.argv[2]  # fiscal dir
v1=open(F+'/raw/fc16_vol1.txt').read().splitlines()
v2=open(F+'/raw/fc16_vol2.txt').read().splitlines()
SRC_V1="https://fincomindia.nic.in/asset/doc/commission-reports/16th-FC/reports/Vol1-Main-Report.pdf"
SRC_V2="https://fincomindia.nic.in/asset/doc/commission-reports/16th-FC/reports/Vol2-Annexures.pdf"
SRC_EM="https://fincomindia.nic.in/asset/doc/commission-reports/16th-FC/16fc-EM.pdf"
def block(lines, start_pat, n=60, after=0):
    for i,l in enumerate(lines):
        if re.search(start_pat,l):
            if after: after-=1; continue
            return lines[i:i+n]
    raise Exception(start_pat)
def rows(blk):
    out={}
    for l in blk:
        l2=re.sub(r'^\s*\d{2,3}\s{2,}','',l)  # page numbers in margin
        m=re.match(r'\s*([A-Za-z][A-Za-z &]+?)\s{2,}([\d,.\s]+)$',l2)
        if not m: continue
        a=abbr(m.group(1))
        if not a: continue
        if a not in out: out[a]=[num(x) for x in m.group(2).split()]
    return out
sh=rows(block(v1,r'Table 8.9 Inter se Share of States',40,after=0) if False else block(v1,r'^\s+Table 8.9 Inter se Share of States',40))
rlb_share=rows(block(v2,r"Inter se Share of States in RLB Grants",40,after=1))
ulb_share=rows(block(v2,r"Inter se Share of States in ULB Grants",45,after=1))
yr=rows(block(v2,r'Annexure 10.5\s*$',45))
basicperf=rows(block(v2,r'Annexure 10.6\s*$',45))
ulbbp=rows(block(v2,r'Annexure 10.7\s*$',45))
YEARS=["2026-27","2027-28","2028-29","2029-30","2030-31"]
sic=[]
for l in block(v2,r'Annexure 10.11\s*$',35):
    m=re.match(r'\s*(.+?)\s{2,}([A-Za-z][A-Za-z ]+?)\s{2,}([\d,]+)\s*$',l)
    if m and abbr(m.group(2)):
        city=m.group(1).strip()
        city={"uc no":"Lucknow","anc i":"Ranchi"}.get(city,city)
        sic.append({"city":city,"st":BY_ABBR[abbr(m.group(2))][0],"st_abbr":abbr(m.group(2)),"population_2011":num(m.group(3))})
out={"_meta":{"title":"16th Finance Commission (award period 2026-27 to 2030-31): tax devolution shares and local body grants by State",
 "unit":"Rs crore for grants; percent for shares","status":"official","as_of":"2026-02-01",
 "notes":["Report submitted to the President 17 Nov 2025, tabled with the Explanatory Memorandum in Feb 2026; the Government accepted the recommendations (EM paras 3, 5, 19).",
  "Vertical devolution: States' share kept at 41 per cent of the divisible pool (EM para 3).",
  "No revenue deficit, sector-specific or State-specific grants (EM para 6).",
  "Total local body grants Rs 7,91,493 crore for 2026-31 (EM para 8): RLB+ULB basic and performance (Annexure 10.5) plus ULB special infrastructure component Rs 56,100 crore (22 cities, Annexure 10.11) plus urbanisation premium Rs 10,000 crore (claimable, not State-allocated in advance).",
  "RLB:ULB 60:40 of basic+performance; basic:performance 80:20; performance split into equal LB and State performance halves; 50 per cent of basic is tied to sanitation/SWM and/or water management; rest untied.",
  "UTs (other than through Union budget) are outside the Finance Commission's State award; no 16th FC State shares or local body grants are recommended for UTs.",
  "State names in the PDF text layer are partly garbled (dropped letters); matched to LGD names by fuzzy match and checked against row totals."],
 "conditions":{"entry_level":["Duly constituted (elected) RLBs and ULBs as required by Parts IX and IX-A","Online public availability in year T of provisional accounts for T-1 and audited accounts for T-2 of all RLBs and ULBs","Regular constitution of the State Finance Commission every five years and laying of the SFC Action Taken Report in the legislature within 6 months"],
  "state_performance":"State transfers a matching grant of at least 20 per cent of the Central FC basic grant to local bodies (Annexure 10.10, para 10.100)",
  "ulb_performance":"Annual increase in ULB own source revenue of at least 5 per cent (Annexure 10.10)",
  "rlb_performance":"OSR increase of 2.5 per cent and exceeding minimum OSR slab for GPs; 75 per cent of GPs qualifying for BPs; 2.5 per cent increase for DPs (Annexure 10.10)",
  "use_rules":["No more than 20 per cent of untied allocation on construction and maintenance of roads","Untied grants not for salaries or establishment","State must pass grants to local bodies within 10 working days of receipt, else with interest at SDL rate","Release in at least two equal instalments a year; eligible local bodies paid without waiting for the rest"],
  "source":SRC_EM},
 "devolution_formula":{"population_2011":17.5,"demographic_performance":10,"area":10,"forest":10,"per_capita_gsdp_distance":42.5,"contribution_to_gdp":10,"source":SRC_V1+"#Table 8.8"},
 "special_infrastructure_component":{"total_cr":56100,"eligible_cities":sic,"source":SRC_V2+"#Annexure 10.11"},
 "sources":{"vol1":SRC_V1,"vol2":SRC_V2,"em":SRC_EM}}}
chk=[]
for a,l,n in STATES:
    r={"st":l,"st_name":n}
    if a in sh: r["tax_share_pct"]=sh[a][0]; r["tax_share_source"]=SRC_V1+"#Table 8.9"
    if a in rlb_share: r["rlb_inter_se_pct"]=rlb_share[a][-1]
    if a in ulb_share: r["ulb_inter_se_pct"]=ulb_share[a][-1]
    if a in yr:
        v=yr[a]
        r["lb_grants"]={y:{"rlb":v[2*i],"ulb":v[2*i+1]} for i,y in enumerate(YEARS)}
        r["lb_grants_total"]={"rlb":v[10],"ulb":v[11],"total":v[10]+v[11]}
        s_r=sum(v[0:10:2]); s_u=sum(v[1:10:2])
        if abs(s_r-v[10])>3 or abs(s_u-v[11])>3: chk.append((a,"yearsum",s_r,v[10],s_u,v[11]))
        r["lb_grants_source"]=SRC_V2+"#Annexure 10.5"
    if a in basicperf:
        v=basicperf[a]; r["rlb_basic_total"]=v[-3]; r["rlb_performance_total"]=v[-2]
    if a in ulbbp:
        v=ulbbp[a]; r["ulb_basic_total"]=v[-3]; r["ulb_performance_total"]=v[-2]
    sc=[c for c in sic if c["st_abbr"]==a]
    if sc: r["sic_cities"]=[c["city"] for c in sc]
    r["status"]="official" if len(r)>2 else "np"
    if r["status"]=="np": r["note"]="UT or State outside the 16th FC State award (no State share or local body grant recommended)"
    out[a]=r
print("tax",len(sh),"rlbsh",len(rlb_share),"ulbsh",len(ulb_share),"yr",len(yr),"bp",len(basicperf),"ulbbp",len(ulbbp),"sic",len(sic))
print("checks",chk)
print("sum tax",round(sum(x[0] for x in sh.values()),3),"sum rlb",sum(out[a]["lb_grants_total"]["rlb"] for a in yr),"sum ulb",sum(out[a]["lb_grants_total"]["ulb"] for a in yr))
dump(out,F+'/fc16.json')
