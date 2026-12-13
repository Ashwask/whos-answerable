import json,glob,os,re,collections
G='national/geo/'; OUT='app/data/'
mg=json.load(open(G+'mgnrega.json')); F=mg['meta']['fields']; ix={f:i for i,f in enumerate(F)}
mgd={r[0]:r for r in mg['rows'] if r[0] is not None}
search=collections.defaultdict(list); stidx={}
def key2(n):
    k=re.sub(r'[^a-z]','',n.lower())[:2]; return k if len(k)==2 else '__'
for f in sorted(glob.glob(G+'gp_*.json')):
    d=json.load(open(f)); m=d['meta']; ab=m['st_abbr']; st=m['st']
    os.makedirs(OUT+f'gp/{ab}',exist_ok=True)
    byd=collections.defaultdict(list)
    for g in d['gps']: byd[g[18]].append(g)
    dists=[]
    for dt,gs in byd.items():
        dn=collections.Counter(g[2] for g in gs).most_common(1)[0][0]
        json.dump({'st':ab,'dt':dt,'dn':dn,'gps':gs},open(OUT+f'gp/{ab}/{dt}.json','w'),ensure_ascii=False,separators=(',',':'))
        r=mgd.get(dt)
        mgr=[round((r[ix['Total_Exp']] or 0)/100,1),int(r[ix['Total_Households_Worked']] or 0),int(r[ix['Total_No_of_HHs_completed_100_Days_of_Wage_Employment']] or 0),r[ix['Average_days_of_employment_provided_per_Household']],r[ix['fin_year']],r[ix['month']]] if r and r[ix['Total_Exp']] is not None else None
        blocks=sorted({g[3] for g in gs if g[3]})
        dists.append({'dt':dt,'n':dn,'gp':len(gs),'blocks':len(blocks),'sagy':sum(1 for g in gs if g[13]),'km':round(sum(g[8] or 0 for g in gs)),'jjm':sum(g[11] or 0 for g in gs),'mg':mgr})
        search[key2(dn)].append([dn,f"District · {m['st_name']}",f"#/d/{ab}/{dt}"])
        for g in gs: search[key2(g[1])].append([g[1],f"Gram panchayat · {g[3]} · {dn}, {ab}",f"#/g/{ab}/{dt}/{g[0]}"])
    dists.sort(key=lambda x:x['n'])
    stidx[st]={'ab':ab,'n':m['st_name'],'dists':dists}
    json.dump({'st':st,'ab':ab,'n':m['st_name'],'dists':dists},open(OUT+f'gp/{ab}/index.json','w'),ensure_ascii=False,separators=(',',':'))
# districts in states with no GP file: from mgnrega
for r in mg['rows']:
    pass
os.makedirs(OUT+'search',exist_ok=True)
for k,v in search.items(): json.dump(v,open(OUT+f'search/{k}.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump({str(k):v['ab'] for k,v in stidx.items()},open(OUT+'gp/states.json','w'))
print(len(stidx),'states',sum(len(v) for v in search.values()),'search rows',len(search),'shards')
