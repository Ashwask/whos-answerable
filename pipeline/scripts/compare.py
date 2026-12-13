import json, re, sys
S="/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/"
mirror=json.load(open(S+"ka_mps.json"))["data"]
log=json.load(open(S+"net/allmp.json"))
def num(s): return float(re.sub(r"[^\d.]","",s))
names={}
for x in log:
    if x.get("url","").endswith("getMpNamesData"):
        for r in json.loads(x["body"]): names[str(r["ID"])]=r["CAPTION"].strip()
off={}; allocrow={}
for x in log:
    u=x.get("url","")
    if u.endswith("getTilesData"):
        combo=json.loads(x["post"])["uname"]; parts=combo.split(",")
        if parts[0]=="18" and parts[2] not in ("","0"):
            t=json.loads(x["body"])
            off[parts[2]]={"combo":combo,"allocated":num(t["Allocated Limit for Hon'ble MPs"][0]),
              "expenditure":num(t["Expenditure on Completed and On-going Works as on Date"][0]),
              "works_recommended":int(t["Works Recommended"][0]),"amount_recommended":num(t["Works Recommended"][1]),
              "works_sanctioned":int(t["Works Sanctioned"][0]),"amount_sanctioned":num(t["Works Sanctioned"][1]),
              "works_completed":int(t["Works Completed"][0]),"amount_completed":num(t["Works Completed"][1]),
              "calamity_consented":num(t["Amount consented for Calamity"][1]),
              "funds_released":None}
    if u.endswith("getTilesReportData"):
        combo=json.loads(x["post"])["combo"]; parts=combo.split(",")
        if parts[0]=="18" and parts[2] not in ("","0"):
            rows=json.loads(json.loads(x["body"])["Allocated Limit"])
            if rows and "MP_NAME" in rows[0]: allocrow[parts[2]]=rows[0]
def norm(s): return re.sub(r"[^a-z]","",s.lower())
results=[]; prio=["P C Mohan","RADHAKRISHNA","JAGADISH SHETTAR","Ramesh Chandappa Jigajinagi","Shri LS Tejasvi Surya","SHOBHA KARANDLAJE","DR C N MANJUNATH"]
for m in mirror:
    mid=next((k for k,v in names.items() if norm(v)==norm(m["mpName"])),None)
    seat=("Lok Sabha: "+m["constituency"]) if m["house"]=="Lok Sabha" else "Rajya Sabha ("+m["constituency"]+")"
    mir={"allocatedAmount":m["allocatedAmount"],"totalRecommendedAmount":m["totalRecommendedAmount"],"totalExpenditure":m["totalExpenditure"],
         "expenditurePercentage":round(m["expenditurePercentage"],2),"recommendedWorksCount":m["recommendedWorksCount"],"completedWorksCount":m["completedWorksCount"]}
    r={"mp":m["mpName"].strip(),"seat":seat,"mirror":mir}
    o=off.get(mid) if mid else None
    if not o:
        r.update(official=None,status="not verifiable",note="No per-MP tile response captured for this MP from the public dashboard.",source="https://mplads.mospi.gov.in/digigov/dashboard.html")
        results.append(r); continue
    a=allocrow.get(mid,{})
    pct=round(100*o["expenditure"]/o["allocated"],2) if o["allocated"] else 0.0
    rpct=round(100*o["amount_recommended"]/o["allocated"],2) if o["allocated"] else 0.0
    of=dict(o); of.update(eSakshi_mp_id=mid,derived_spent_pct_of_allocation=pct,derived_recommended_pct_of_allocation=rpct,
        tenure_start=a.get("TENURE_START_DATE"),tenure_end=a.get("TENURE_END_DATE"),constituency_official=a.get("CONSTITUENCY"))
    r["official"]=of
    dpp=round(pct-mir["expenditurePercentage"],2)
    def near(x,y): return abs(x-y)<=max(2,0.05*max(x,y))
    worksok=near(o["works_recommended"],mir["recommendedWorksCount"]) and near(o["works_completed"],mir["completedWorksCount"])
    same_exp=abs(o["expenditure"]-mir["totalExpenditure"])<1
    alloc_diff=abs(o["allocated"]-mir["allocatedAmount"])>1
    parts=[f"spent % (expenditure / allocated limit): mirror {mir['expenditurePercentage']}, official {pct} (diff {dpp} pp)",
           f"expenditure: mirror {mir['totalExpenditure']:,.0f}, official {o['expenditure']:,.2f}",
           f"allocation: mirror {mir['allocatedAmount']:,.2f}, official {o['allocated']:,.2f}",
           f"works recommended: mirror {mir['recommendedWorksCount']}, official {o['works_recommended']}",
           f"works completed: mirror {mir['completedWorksCount']}, official {o['works_completed']}",
           f"amount recommended: mirror {mir['totalRecommendedAmount']:,.0f}, official {o['amount_recommended']:,.2f}"]
    if abs(dpp)<=1 and worksok:
        st="match"
    elif same_exp and alloc_diff and worksok:
        st="definition differs"; parts.insert(0,"Same expenditure and works, but the allocation denominator differs (official allocated limit includes amounts the mirror does not).")
    else:
        st="mismatch"
    r.update(status=st,note="; ".join(parts),source=f"https://mplads.mospi.gov.in/digigov/dashboard.html (public filter: State=Karnataka, MP Name; page XHR POST https://mplads.mospi.gov.in/rest/PreLoginDashboardData/getTilesData uname={o['combo']})")
    results.append(r)
results.sort(key=lambda r:(0 if any(norm(p)==norm(r["mp"]) for p in prio) else 1))
summ={}
for r in results: summ[r["status"]]=summ.get(r["status"],0)+1
json.dump({"results":results,"summary":summ},open(S+"verify/_cmp.json","w"),indent=1)
print(summ)
for r in results: print(r["status"][:10].ljust(10),r["mp"][:35].ljust(35),r["note"][:260] if r["official"] else r["note"])
