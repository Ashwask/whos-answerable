import pyarrow.parquet as pq, json, sys
S='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad'
ABBR={1:'JK',2:'HP',3:'PB',4:'CH',5:'UK',6:'HR',7:'DL',8:'RJ',9:'UP',10:'BR',11:'SK',12:'AR',13:'NL',14:'MN',15:'MZ',16:'TR',17:'ML',18:'AS',19:'WB',20:'JH',21:'OD',22:'CG',23:'MP',24:'GJ',27:'MH',28:'AP',29:'KA',30:'GA',31:'LD',32:'KL',33:'TN',34:'PY',35:'AN',36:'TS',37:'LA',38:'DN'}
v={}
for r in pq.read_table(S+'/villages_raw/villages.parquet',columns=['state_lgd','stname','dist_lgd_now','dtname_now']).to_pylist():
  if r['dist_lgd_now'] is None: continue
  v[int(r['dist_lgd_now'])]=dict(st=int(r['state_lgd']),st_name=r['stname'],dt_name=r['dtname_now'])
m={}
for r in pq.read_table(S+'/villages_raw/mgnrega.parquet',columns=['dist_lgd','dtname','stname','state_lgd']).to_pylist():
  if not r['dist_lgd']: continue
  m[int(r['dist_lgd'])]=dict(st=int(r['state_lgd']),st_name=r['stname'],dt_name=r['dtname'])
abolished={781,780,779,778,769,776,773,783,771}  # Rajasthan districts absent from current LGD village mapping (abolished Dec 2024)
out={}
vst={x['st'] for x in v.values()}
for k,x in m.items():
  if k in abolished: continue
  out[k]=dict(x, alt=x['dt_name'])
for k,x in v.items():
  if k==766 and x['st']==23:  # villages file maps Mauganj to 766; LGD 766 is Itanagar Capital Complex (AR)
    continue
  alt=out.get(k,{}).get('alt',x['dt_name'])
  out[k]=dict(x,alt=alt)
for k in out: out[k]['abbr']=ABBR[out[k]['st']]
json.dump(out,open(S+'/national/officials/work/master.json','w'),ensure_ascii=False)
import collections
print(len(out)); print(sorted(collections.Counter(x['abbr'] for x in out.values()).items()))
