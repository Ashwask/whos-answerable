import json,re,collections,pandas as pd
exec(open('build_city.py').read().split('# ---------- bills ----------')[0])  # reuse weights()
O='oss/data/'
b=pd.read_pickle(O+'bills_clean.pkl'); b=b[b.paid&(b.ward_scheme!='special')].copy()
st=pd.read_pickle(O+'work_status.pkl')['status']
b['desc']=(b.work_description.fillna('')+' '+b.work_order_title.fillna('')).str.replace(r'\s+',' ',regex=True).str.strip()
b['ddo']=b.ddo_name.fillna('').str.replace(r'^ddo\d+\s+','',regex=True)
g=b.groupby(['ward_scheme','ward_number','job_number']).agg(desc=('desc','first'),con=('entity',lambda x:'; '.join(sorted(set(x)))[:70]),ddo=('ddo','first'),last=('date','max'),net=('net_amount','sum'),bill=('work_bill_id','max')).reset_index()
g['status']=g.job_number.map(st)
W=collections.defaultdict(list)
for (sch,n),grp in g.groupby(['ward_scheme','ward_number']):
    ws={k:v for k,v in weights(sch,n).items() if v>=0.3}
    for gid in ws:
        for r in grp.itertuples(): W[gid].append(r)
out={}
for gid,rs in W.items():
    rs=sorted(rs,key=lambda r:str(r.last),reverse=True)[:10]
    out[gid]=[[r.desc[:120],r.con,r.ddo[:70],str(r.last)[:7],round(r.net/1e5,1),(r.status or 'NF').replace(' (running bills only)',''),str(int(r.bill))] for r in rs]
open('ward_works.js','w').write('const WARDWORKS='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n')
print('wards with works',len(out),'KB',len(json.dumps(out))//1024); print(out.get('1-4',[])[:2])
