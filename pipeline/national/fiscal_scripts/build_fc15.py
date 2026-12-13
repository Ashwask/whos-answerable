import sys, json, os
sys.path.insert(0, sys.argv[1]); from common import *; from parse_ls import rows, text_rows
F=sys.argv[2]; S=F+'/docs/IN/sansad/'
def src(fn,desc): return {"url":next(m['url'] for m in json.load(open(F+'/raw/sansad_manifest.json')) if m['file'].endswith(fn+'.pdf')),"doc":"docs/IN/sansad/"+fn+".pdf","sha256":sha256(S+fn+'.pdf'),"desc":desc}
Y6=["2020-21","2021-22","2022-23","2023-24","2024-25","2025-26"]; Y4=["2021-22","2022-23","2023-24","2024-25"]
# MoPR LS U4126 17.03.2026: alloc/release pairs 2020-21..2025-26 + total
mopr=rows(S+'LS18_U4126_17032026.pdf',10)
t=text_rows(S+'LS18_U4126_17032026.txt',14)
for a in t:
    if a not in mopr: mopr[a]=t[a]
mopr2=rows(S+'LS18_U1440_09122025.pdf',10,pages=range(4,9))
# MoF LS U2609 17.03.2025
mof_all=text_rows(S+'LS18_U2609_17032025.txt',4)
txt=open(S+'LS18_U2609_17032025.txt').read()
iA=txt.find('Annexure-II(A)'); iB=txt.find('Annexure-II(B)')
def blockrows(s):
    import re
    out={}; lines=s.splitlines(); pend=''
    for i,l in enumerate(lines):
        m=re.match(r'\s*\d*\s*([A-Za-z][A-Za-z &]*?)?\s*([\d.]+(?:\s+[\d.]+){7})\s*$',l)
        if m:
            name=(m.group(1) or '').strip()
            # names split across lines: look at previous and next lines
            cand=[name, (lines[i-1].strip()+' '+name).strip(), (name+' '+lines[i+1].strip()).strip(), (lines[i-1].strip()+' '+lines[i+1].strip()).strip()]
            a=None
            for c in cand:
                c=re.sub(r'^\d+\s*','',c); a=abbr(c,0.85)
                if a: break
            if a and a not in out: out[a]=[float(x) for x in m.group(2).split()]
    return out
ulb=rows(S+'LS18_U2609_17032025.pdf',8,pages=[3]); rlb=rows(S+'LS18_U2609_17032025.pdf',8,pages=[4]); mof_all=rows(S+'LS18_U2609_17032025.pdf',4,pages=[2])
rec=json.load(open(F+'/raw/fc15_rec.json'))
out={"_meta":{"title":"15th Finance Commission local body grants 2021-26: recommended vs released, by State","unit":"Rs crore","status":"official","as_of":"2026-03-17",
 "notes":["recommended: 15th FC Report Vol II Annex 7.4 (RLB/ULB by year), 7.5 (Million-Plus city challenge fund vs other ULBs), 7.10 (health grants).",
  "released.mopr: Ministry of Panchayati Raj, Lok Sabha Unstarred Q 4126 answered 17.03.2026, RLB allocation and release attributed to the award year (2020-21 interim year included for context).",
  "released.mof: Ministry of Finance (Dept of Expenditure), Lok Sabha Unstarred Q 2609 answered 17.03.2025, RLB and ULB allocation and release by year; 2024-25 releases only up to 10.03.2025.",
  "MoPR and MoF year columns are not the same basis: MoPR attributes releases to the award year they belong to (a withheld 2021-22 instalment paid in 2023 counts under 2021-22); MoF figures follow its own year bucketing, which can exceed the year's allocation (e.g. catch-up of withheld instalments). Compare five-year totals rather than single years; see checks.json.",
  "Health grant releases by State were not found in a single official State-wise table within the time budget; recorded as np.",
  "UTs are outside the 15th FC State-wise local body award."],
 "sources":{"recommended":rec['res']['KA']['recommended']['source'],
  "mopr_rlb_release":src('LS18_U4126_17032026','MoPR LS USQ 4126, 17.03.2026, Annexure: RLB allocation and release FY 2020-21 to 2025-26'),
  "mopr_rlb_release_dec2025":src('LS18_U1440_09122025','MoPR LS USQ 1440, 09.12.2025, Annexure II (earlier snapshot)'),
  "mof_release":src('LS18_U2609_17032025','MoF LS USQ 2609, 17.03.2025, Annexure I (all FC grants released), II-A (ULB), II-B (RLB)'),
  "mopr_release_orders":"https://panchayat.gov.in/document-category/release-order-of-finance-commission-grants-to-rlbs-issued-by-ministry-of-finance/"},
 "mpc_ua_partial":rec['mpc_ua_partial']}}
for a,l,n in STATES:
    r=rec['res'][a]; e={"st":l,"st_name":n,"status":r['status'],"recommended":r.get('recommended')}
    if r['status']!='official': e['note']=r.get('note'); out[a]=e; continue
    rel={}
    if a in mopr:
        v=mopr[a]
        for i,y in enumerate(Y6): rel.setdefault(y,{})["rlb_mopr"]={"allocation":v[2*i],"release":v[2*i+1]}
    if a in mopr2:
        v=mopr2[a]
        for i,y in enumerate(Y6): rel.setdefault(y,{})["rlb_mopr_snapshot_20251209"]={"allocation":v[2*i],"release":v[2*i+1]}
    if a in rlb:
        v=rlb[a]
        for i,y in enumerate(Y4): rel.setdefault(y,{})["rlb_mof"]={"allocation":v[2*i],"release":v[2*i+1]}
    if a in ulb:
        v=ulb[a]
        for i,y in enumerate(Y4): rel.setdefault(y,{})["ulb_mof"]={"allocation":v[2*i],"release":v[2*i+1]}
    if a in mof_all:
        v=mof_all[a][-4:]
        for i,y in enumerate(Y4): rel.setdefault(y,{})["all_fc_grants_mof"]=v[i]
    if "2024-25" in rel: rel["2024-25"]["mof_cutoff"]="2025-03-10"
    e["released"]=rel
    gaps={}
    if a in mopr:
        v=mopr[a]; al=sum(v[2:12:2]); re_=sum(v[3:12:2])
        gaps["rlb_2021_26_mopr"]={"allocation":al,"released":round(re_,2),"not_released":round(al-re_,2),"released_pct":round(100*re_/al,1) if al else None,"as_of":"2026-03-17"}
    if a in ulb:
        v=ulb[a]; al=sum(v[0::2]); re_=sum(v[1::2])
        gaps["ulb_2021_25_mof"]={"allocation":al,"released":round(re_,2),"not_released":round(al-re_,2),"released_pct":round(100*re_/al,1) if al else None,"as_of":"2025-03-10"}
    gaps["health"]={"status":"np","note":"State-wise health grant releases not located in an official State-wise table"}
    e["gaps"]=gaps
    out[a]=e
print("mopr",len(mopr),"mopr2",len(mopr2),"mof rlb",len(rlb),"ulb",len(ulb),"all",len(mof_all))
missing=[a for a,l,n in STATES if rec['res'][a]['status']=='official' and (a not in mopr or a not in rlb or a not in ulb)]
print("missing",missing)
dump(out,F+'/fc15.json')
