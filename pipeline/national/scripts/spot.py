import json, re, io, time, random, urllib.request, urllib.parse, os, sys
import pandas as pd
D='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national'
UA="whos-answerable-civic/0.1 (transparency research)"
YEARS={'AP':2024,'AR':2024,'OD':2024,'SK':2024,'HR':2024,'JK':2024,'MH':2024,'JH':2024,'DL':2025,'BR':2025,'AS':2026,'KL':2026,'PY':2026,'TN':2026,'WB':2026,
'MZ':2023,'MP':2023,'RJ':2023,'TS':2023,'CG':2023,'KA':2023,'GA':2022,'GJ':2022,'HP':2022,'MN':2022,'ML':2023,'NL':2023,'PB':2022,'TR':2023,'UP':2022,'UK':2022}
random.seed(20261212)
res={}
os.makedirs(D+'/dl/wiki',exist_ok=True)
def toks(s): return set(t for t in re.split(r'[^a-z]+',str(s).lower()) if len(t)>2)
for st,y in YEARS.items():
    rows=json.load(open(f'{D}/elected/mlas_{st}.json'))
    name=rows[0]['st_name']
    title=f'{y} {name} Legislative Assembly election'
    url='https://en.wikipedia.org/wiki/'+urllib.parse.quote(title.replace(' ','_'))
    if st in ('TN','UP','PB'):
        title=f'List of constituencies of the {name} Legislative Assembly'
        url='https://en.wikipedia.org/wiki/'+urllib.parse.quote(title.replace(' ','_'))
    fn=f'{D}/dl/wiki/ae_{st}'+('_list' if st in ('TN','UP','PB') else '')+'.html'
    if not os.path.exists(fn):
        try:
            time.sleep(1.1)
            h=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=60).read().decode()
            open(fn,'w').write(h)
        except Exception as e:
            res[st]=dict(url=url,error=str(e)); continue
    h=open(fn).read()
    try: tabs=pd.read_html(io.StringIO(h))
    except Exception as e: res[st]=dict(url=url,error=str(e)); continue
    # build ac_no -> row text from tables that have a numeric first-ish col
    wmap={}
    for t in tabs:
        if t.shape[0]<10: continue
        for r in t.astype(str).itertuples(index=False):
            v=[str(c) for c in r]
            for j in range(min(3,len(v))):
                if re.fullmatch(r'\d{1,3}',v[j].strip().strip('"')):
                    no=int(v[j].strip().strip('"')); wmap.setdefault(no,[]).append(' '.join(v)); break
    pool=[r for r in rows if not r.get('bye') and r['status']=='official']
    samp=random.sample(pool,3)
    out=[]
    for r in samp:
        no=int(r['ac_id'].split('-')[1])
        cands=wmap.get(no,[])
        nt=toks(r['name']); need=2 if len(nt)>=2 else 1
        def ok(c):
            ct=toks(c); m=len(nt&ct)
            # fuzzy: allow small spelling diffs
            if m<need:
                import difflib
                m=sum(1 for a in nt if any(difflib.SequenceMatcher(None,a,b).ratio()>=0.8 for b in ct))
            return m>=need
        hit=any(ok(c) for c in cands)
        out.append(dict(ac_id=r['ac_id'],ac=r['ac'],eci=r['name'],party=r['party'],match=hit,wiki=(cands[0][:200] if cands else None)))
    res[st]=dict(url=url,checks=out)
json.dump(res,open(D+'/dl/spot.json','w'),indent=1,ensure_ascii=False)
for st,v in res.items():
    if 'error' in v: print(st,'ERROR',v['error']); continue
    for c in v['checks']: print(st,c['ac_id'],c['eci'],'|',c['match'],'|',(c['wiki'] or '')[:140])
