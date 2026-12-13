import sys, json, glob, os, re
sys.path.insert(0, sys.argv[1]); from common import *
F=sys.argv[2]; TODAY="2026-12-12"
EGS="https://egramswaraj.gov.in/RecExpReportNew.do?finYear={fy}&scheme_uid=3287"
FYS=["2021-2022","2022-2023","2023-2024","2024-2025","2025-2026","2026-2027"]
def sfy(fy): return fy[:5]+fy[-2:]
fc15=json.load(open(F+'/fc15.json')); fc16=json.load(open(F+'/fc16.json'))
checks=[]
def chk(**k): checks.append(k)
# ---- eGramSwaraj state-level receipts (all tiers consolidated), district and GP files
egs_state={}
for fy in FYS:
    p=F+f'/raw/egs/state_{fy}.json'
    if not os.path.exists(p): continue
    for s in [x for x in (json.load(open(p)) or []) if x]:
        a=BY_LGD.get(s['statecode']); 
        if not a: continue
        cr=lambda x: round((x or 0)/1e7,2)
        egs_state.setdefault(a,{})[sfy(fy)]={"opening_balance_cr":cr(s['consUntiedOb']+s['constiedOb']),
          "received_cr":cr(s['consUntiedDirect']+s['consUntiedAuto']+s['constiedDirect']+s['constiedAuto']),
          "spent_cr":cr(s['consUntiedPv']+s['constiedPv']),
          "untied":{"received_cr":cr(s['consUntiedDirect']+s['consUntiedAuto']),"spent_cr":cr(s['consUntiedPv'])},
          "tied":{"received_cr":cr(s['constiedDirect']+s['constiedAuto']),"spent_cr":cr(s['constiedPv'])},
          "source":EGS.format(fy=fy)}
egs_dist={}
for p in glob.glob(F+'/raw/egs/zpvp_*_*.json'):
    sc,fy=re.match(r'.*zpvp_(\d+)_(\d{4}-\d{4})\.json',p).groups(); a=BY_LGD.get(int(sc))
    if not a: continue
    for d in [x for x in (json.load(open(p)) or []) if x]:
        e=egs_dist.setdefault(a,{}).setdefault(str(d['lBCode']),{"zp_name":d['localBodyNameEnglish'],"y":{}})
        e["y"][sfy(fy)]={"ob":d['totOb'],"received":round(d['totReceiptDirect']+d['totReceiptAuto'],2),"spent":d['totPaymentAmount'],
           "untied_received":round(d['untiedReceiptDirect']+d['untiedReceiptAuto'],2),"tied_received":round(d['tiedReceiptDirect']+d['tiedReceiptAuto'],2),
           "untied_spent":d['untiedPaymentAmount'],"tied_spent":d['tiedPaymentAmount']}
gp_cov={}
for a in sorted(egs_dist):
    l=BY_ABBR[a][0]; gps={}; flat=False
    for p in glob.glob(F+f'/raw/egs/vp_{l}_*_*.json'):
        dc,fy=re.match(r'.*vp_\d+_(\d+)_(\d{4}-\d{4})\.json',p).groups()
        for g in [x for x in (json.load(open(p)) or []) if x]:
            e=gps.setdefault(str(g['bpCode']),{"name":g['bpName'],"block_lb":g['zpCode'],"block":g['zpName'],"dist_lb":int(dc),"y":{}})
            e["y"][sfy(fy)]={"ob":g['totOb'],"received":round(g['totReceiptDirect']+g['totReceiptAuto'],2),"spent":g['totPaymentAmount'],
              "untied":[round(g['untiedReceiptDirect']+g['untiedReceiptAuto'],2),g['untiedPaymentAmount']],"tied":[round(g['tiedReceiptDirect']+g['tiedReceiptAuto'],2),g['tiedPaymentAmount']]}
    if not gps and len(egs_dist[a])>60:
        flat=True
        for k,z in egs_dist[a].items():
            gps[k]={"name":z["zp_name"],"y":{y:{"ob":v["ob"],"received":v["received"],"spent":v["spent"],"untied":[v["untied_received"],v["untied_spent"]],"tied":[v["tied_received"],v["tied_spent"]]} for y,v in z["y"].items()}}
    if not gps: continue
    yrs=sorted({y for g in gps.values() for y in g['y']})
    out={"meta":{"title":f"15th Finance Commission grant receipts and spending per gram panchayat, {BY_ABBR[a][1]}","st":l,"st_name":BY_ABBR[a][1],"st_abbr":a,
      "status":"official","as_of":TODAY,"years":yrs,"unit":"rupees",
      "fields":{"key":"gram panchayat LGD local body code (same as gp in geo/gp_<ST>.json)","name":"GP name in eGramSwaraj","block_lb":"block panchayat LGD local body code","dist_lb":"district panchayat LGD local body code",
        "y.<fy>.ob":"opening balance of XV FC funds in the GP's books","y.<fy>.received":"XV FC receipts in the year (direct + auto/PFMS)","y.<fy>.spent":"payments (vouchers) in the year",
        "y.<fy>.untied":"[received, spent] basic (untied) grant","y.<fy>.tied":"[received, spent] tied grant"},
      "source":"https://egramswaraj.gov.in/recExpVpNew.do?finYear=<fy>&schemeCode=3287&stateCode=%d&districtCode=<dist_lb> (public JSON behind eGramSwaraj report 'XVFC Receipt and Expenditure', RecExpReportNew.do)"%l,
      "flat_state":flat,"caveat":"Where flat_state is true, eGramSwaraj reports village-level bodies (e.g. village councils) directly at the first drill-down and keys are those bodies' LGD local body codes. Figures are what panchayats booked in eGramSwaraj/PFMS accounting; receipts lag Union releases and include State-routed transfers; not audited."},"gps":gps}
    dump(out,F+f'/fc15_gp_{a}.json'); gp_cov[a]={"gps":len(gps),"years":yrs}
# ---- release orders
ro=json.load(open(F+'/raw/mopr_ro_parsed.json'))
for a,l,n in STATES:
    e=fc15[a]
    if a in egs_state: e.setdefault("released",{}); e["egramswaraj_receipts"]=egs_state[a]
    if a in egs_dist: e["egramswaraj_by_district_panchayat"]={"unit":"rupees","source":"https://egramswaraj.gov.in/recExpZpVpNew.do?finYear=<fy>&schemeCode=3287&stateCode=%d"%l,"note":"sum over village panchayats in each district panchayat (key = district panchayat LGD local body code)","zp":egs_dist[a]}
    ords=[o for o in ro if a in o['states']]
    if ords: e["mof_release_orders_rlb"]=[{k:o[k] for k in ("title","listed_date","grant","fy","instalments","total_cr","release_no","pdf","doc","sha256")}|({"shared_with":o['states']} if len(o['states'])>1 else {}) for o in ords]
    if a in gp_cov: e["gp_file"]=f"fc15_gp_{a}.json"
    if e.get("status")=="official":
        rec=e["recommended"]["years"]
        for y,v in e["released"].items():
            if y in rec:
                for k,rk in (("rlb_mopr","rlb_total"),("rlb_mof","rlb_total"),("ulb_mof","ulb_total")):
                    if k in v and abs(v[k]["allocation"]-rec[y][rk])>1:
                        chk(layer="fc15",st=a,fy=y,item=f"{k} allocation vs 15th FC recommended",a={"value":v[k]["allocation"],"source":k},b={"value":rec[y][rk],"source":"15th FC Annex 7.4"},match=False,note="allocation in ministry answer differs from report annex")
            if "rlb_mopr" in v and "rlb_mof" in v:
                x,yv=v["rlb_mopr"]["release"],v["rlb_mof"]["release"]
                if abs(x-yv)>0.5: chk(layer="fc15",st=a,fy=y,item="RLB release: MoPR vs MoF",a={"value":x,"source":"MoPR LS USQ 4126 (17.03.2026)"},b={"value":yv,"source":"MoF LS USQ 2609 (17.03.2025)"},match=False,
                    diff=round(x-yv,2),note="different bases: MoPR attributes to award year and is a later snapshot; MoF 2024-25 only to 10.03.2025")
                else: chk(layer="fc15",st=a,fy=y,item="RLB release: MoPR vs MoF",a={"value":x,"source":"MoPR"},b={"value":yv,"source":"MoF"},match=True)
        R=e["released"]
        try:
            m4=sum(R[y]["rlb_mopr"]["release"] for y in ["2021-22","2022-23","2023-24"]); f4=sum(R[y]["rlb_mof"]["release"] for y in ["2021-22","2022-23","2023-24"])
            chk(layer="fc15",st=a,fy="2021-24 total",item="RLB released 2021-22 to 2023-24: MoPR vs MoF",a={"value":round(m4,2),"source":"MoPR"},b={"value":round(f4,2),"source":"MoF"},match=abs(m4-f4)<=max(1,0.01*f4),diff=round(m4-f4,2),
                note="three full years so cutoff dates matter less; residual differences reflect year attribution of withheld instalments released later")
        except KeyError: pass
        if a in egs_state:
            for y,v in R.items():
                if "rlb_mopr" in v and y in egs_state[a]:
                    chk(layer="fc15",st=a,fy=y,item="RLB: Union release (MoPR, award year) vs receipts booked by panchayats in eGramSwaraj (financial year)",a={"value":v["rlb_mopr"]["release"],"source":"MoPR LS USQ 4126"},b={"value":egs_state[a][y]["received_cr"],"source":egs_state[a][y]["source"]},
                        match=None,diff=round(v["rlb_mopr"]["release"]-egs_state[a][y]["received_cr"],2),note="informational: timing (release vs booking year) and State-share/excluded-area routing differ; large persistent gaps merit questions")
dump(fc15,F+'/fc15.json')
# ---- FC16 checks
tot=sum(fc16[a]["lb_grants_total"]["total"] for a in fc16 if a!="_meta" and "lb_grants_total" in fc16[a])
chk(layer="fc16",st="IN",item="RLB+ULB (Annex 10.5) + SIC 56,100 + urbanisation premium 10,000 = EM total 7,91,493",a={"value":tot+56100+10000,"source":"Vol II Annex 10.5 + EM paras 15,16"},b={"value":791493,"source":"EM para 8"},match=(tot+56100+10000)==791493)
s=round(sum(fc16[a].get("tax_share_pct",0) for a in fc16 if a!="_meta"),3)
chk(layer="fc16",st="IN",item="inter se tax shares sum to 100",a={"value":s,"source":"Table 8.9"},b={"value":100,"source":"definition"},match=abs(s-100)<0.01)
for a in fc16:
    if a=="_meta" or "lb_grants_total" not in fc16[a]: continue
    g=fc16[a]
    ok=abs(g["rlb_basic_total"]+g["rlb_performance_total"]-g["lb_grants_total"]["rlb"])<=2 and abs(g["ulb_basic_total"]+g["ulb_performance_total"]-g["lb_grants_total"]["ulb"])<=2
    if not ok: chk(layer="fc16",st=a,item="basic+performance = Annex 10.5 total",match=False)
# ---- state budgets
bp=json.load(open(F+'/raw/budgets_parsed.json')); man=json.load(open(F+'/raw/prs_manifest.json'))
sb={"_meta":{"title":"State budgets: total spend and capital outlay, and spend on roads and bridges, water supply and sanitation, urban development, rural development, panchayati raj",
  "unit":"Rs crore","status":"official","as_of":TODAY,
  "source_note":"PRS Legislative Research State Budget Analysis pages (prsindia.org, CC BY 4.0), compiled by PRS from each State's budget documents. Values: actual (accounts), be (budget estimate), re (revised estimate).",
  "heads":{"total_expenditure":"total expenditure incl. debt repayment","net_expenditure":"expenditure excl. debt repayment (revenue exp + capital outlay + loans)","capital_outlay":"State capital outlay (all sectors)",
    "roads_bridges":"sector expenditure (revenue + capital) on roads and bridges","water_supply_sanitation":"sector expenditure on water supply and sanitation","urban_development":"sector expenditure on urban development",
    "rural_development":"sector expenditure on rural development","panchayati_raj":"only where PRS lists it separately"},
  "limits":["PRS sector tables give total (revenue + capital) spend per sector, not capital outlay per sector; capital outlay is reported for the State as a whole.","PRS lists a State's largest sectors only, so a head may be absent for a State in a year (absent = not in PRS table, not zero).","Panchayati raj is rarely a separate PRS line; mostly absent.","State finance department documents were not parsed (formats differ per State); second source used is PRS's own earlier-year analysis (same figure reported in two PRS reports), see checks.json."]}}
for a,l,n in STATES:
    r=bp["res"].get(a)
    src={f"prs_{m['fy']}":m['page'] for m in man if m['st']==a}
    pdfs=[{"url":m['pdf'],"doc":m['file'],"sha256":m['sha256']} for m in man if m['st']==a and m.get('pdf')]
    if not r: sb[a]={"st":l,"st_name":n,"status":"np","note":"no PRS State budget analysis (UT without legislature, or not covered)"}; continue
    e={"st":l,"st_name":n,"status":"official","source":src,"pdf":pdfs}
    for fy in sorted(r):
        e[fy]={h:{k:v["value"] for k,v in x.items()} for h,x in r[fy].items()}
        e[fy]["_tables"]=sorted({v["table"][:90] for x in r[fy].values() for v in x.values()})
    sb[a]=e
dump(sb,F+'/state_budgets.json')
for c in bp["conflicts"]:
    chk(layer="state_budgets",st=c["st"],fy=c["fy"],item=f"{c['head']} {c['kind']}",a={"value":c["a"]["value"],"source":c["a"]["source"],"table":c["a"]["table"][-80:]},b={"value":c["b"]["value"],"source":c["b"]["source"],"table":c["b"]["table"][-80:]},match=False,diff=c["b"]["value"]-c["a"]["value"],
        note="rounding" if abs(c["b"]["value"]-c["a"]["value"])<=2 else "PRS reports disagree; check State budget document")
# agreements between PRS 2025-26 and 2026-27 pages on 2025-26 BE / 2024-25 figures
agree=bp.get("agreements",0)
summary={"total":len(checks),"mismatches":sum(1 for c in checks if c.get("match") is False),"matches":sum(1 for c in checks if c.get("match") is True),"informational":sum(1 for c in checks if c.get("match") is None)}
dump({"_meta":{"as_of":TODAY,"summary":summary,"note":"match true/false = two sources state the same figure; null = related figures shown side by side (different definitions), not a mismatch"},"checks":checks},F+'/checks.json')
print(summary, "gp states", gp_cov)
