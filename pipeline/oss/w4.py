import pandas as pd,re,json,sys
b=pd.read_csv('bills.csv.zip',low_memory=False,usecols=['date','ward_number','ward_name','ward_scheme','work_bill_id','job_number','work_description','work_order_title','work_order_date','budget_head','contractor_name','ddo_name','gross_amount','net_amount','deduction_amount'])
b['desc']=(b.work_description.fillna('')+' '+b.work_order_title.fillna('')).str.replace(r'\s+',' ',regex=True).str.strip()
b['ddo']=b.ddo_name.fillna('').str.replace(r'^ddo\d+\s+','',regex=True)
b['contractor']=b.contractor_name.fillna('NF').str.replace(r'^\d{5,6}\s+','',regex=True).str.replace(r'\s+',' ',regex=True).str.strip()
localddo=b.ddo.str.contains(r'Gandinagar West|Shivajinagar East|Major Road (?:East|West) Central|Electrical East Zone|M P E D Central|SWD Central|Horticulture East|Project East',case=False)
lw=((b.ward_scheme=='198')&b.ward_number.isin([93,110,94]))|((b.ward_scheme=='225')&b.ward_number.isin([117,118,123]))|((b.ward_scheme=='243')&b.ward_number.isin([128,129,133]))
strict=r'kumara\s*park|kumarapark|k\s*p\s*(?:west|east)|kumara\s*krupa|kumarakrupa|shivananda\s*circle|sivananda\s*circle|grade separator at shivananda|upper\s*pipe\s*line|upper\s*pipeline|north\s*park\s*road'
local=r'railway\s*parallel|west\s*park\s*road|east\s*park\s*road|yadava\s*college|hare\s*krishna|harekrishna'
hit=(b.desc.str.contains(strict,case=False)&(localddo|lw))|(lw&b.desc.str.contains(local,case=False))
def svc(t):
    t=t.lower()
    for k,pat in [('Garbage','garbage|solid waste|swm|sweep|auto tipper|compactor|debris|black spot|pourakarmika'),('Streetlights','street ?light|slm|led|lighting'),('Drains','drain|swd|culvert|desilt|nala|valley'),('Footpaths','footpath|foot path|pavement|kerb'),('Parks','park|garden|tree|horticult|greenery|gym|fitness|bench'),('Roads','road|asphalt|white ?top|pothole|concret|junction|flyover|underpass|grade separator')]:
        if re.search(pat,t): return k
    return 'Other'
s=b[hit].copy(); s['service']=(s.desc+' '+s.budget_head.fillna('')).map(svc)
g=s.groupby('job_number').agg(desc=('desc','first'),service=('service','first'),contractor=('contractor',lambda x:'; '.join(sorted(set(x)))),ddo=('ddo','first'),wo=('work_order_date','min'),first=('date','min'),last=('date','max'),bills=('work_bill_id','count'),net=('net_amount','sum'),gross=('gross_amount','sum'),ded=('deduction_amount','sum')).reset_index().sort_values('net',ascending=False)
g.to_csv('kumarapark_works.csv',index=False)
print(len(g),'works ₹cr',round(g.net.sum()/1e7,2),g.service.value_counts().to_dict())
leg=((b.ward_scheme=='198')&b.ward_number.isin([93,110]))|((b.ward_scheme=='225')&b.ward_number.isin([117,118]))|((b.ward_scheme=='243')&b.ward_number.isin([128,129]))
l=b[leg].copy(); l['service']=(l.desc+' '+l.budget_head.fillna('')).map(svc)
summ={}
for sv,grp in l.groupby('service'):
    c=grp.groupby('contractor').agg(bills=('work_bill_id','count'),net=('net_amount','sum'),first=('date','min'),last=('date','max'),ded=('deduction_amount','sum'),gross=('gross_amount','sum')).sort_values('net',ascending=False)
    d=grp.groupby('ddo').agg(bills=('work_bill_id','count'),first=('date','min'),last=('date','max')).sort_values('bills',ascending=False)
    summ[sv]={'net_cr':round(grp.net_amount.sum()/1e7,2),'bills':int(len(grp)),'n_contractors':int(len(c)),'first':str(grp.date.min()),'last':str(grp.date.max()),
      'top':[[i,int(r.bills),round(r.net/1e5,1),str(r['first']),str(r['last']),round(100*r.ded/r.gross,1) if r.gross else None] for i,r in c.head(6).iterrows()],
      'ddo':[[i,int(r.bills),str(r['first']),str(r['last'])] for i,r in d.head(4).iterrows()]}
json.dump(summ,open('ward4_service_summary.json','w'),ensure_ascii=False,indent=1)
for k,v in summ.items(): print(k,v['net_cr'],'cr',v['bills'],'bills',v['n_contractors'],'contractors | DDO:',[x[0][:40] for x in v['ddo'][:2]])
print('legacy bills total ₹cr',round(l.net_amount.sum()/1e7,2),'dates',l.date.min(),l.date.max())
