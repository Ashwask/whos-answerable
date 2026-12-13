import re,sys,json
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
def blocks(path):
    lines=open(path,encoding='utf-8',errors='ignore').read().split('\n')
    st=max(i for i,l in enumerate(lines) if re.search(r'Annexure[ -]*(II|2)\b',l))
    rx=re.compile(r'^(\s*)(\d+)\s+(\d+)\s*-\s*(\S.*?)(\s{2,}|$)')
    out={};cur=None
    for l in lines[st:]:
        m=rx.match(l)
        if m:
            no=int(m.group(3))
            if no not in out:
                c0=l.index(m.group(4)); rest=l[c0+len(m.group(4)):]
                c1=c0+len(m.group(4))+(len(rest)-len(rest.lstrip())) if rest.strip() else c0+30
                cur={'first':m.group(4).strip(),'left':[l[:c1]],'c1':c1};out[no]=cur;continue
        if cur and len(cur['left'])<4: cur['left'].append(l[:cur['c1']])
    return out
corp={'C':'9402','E':'9403','W':'9404','N':'9405','S':'9406'}
W=json.load(open(sys.argv[1]))['wards']
res={}
B={k:blocks(f'{sys.argv[2]}/{v}.txt') for k,v in corp.items()}
for w in W:
    c=w['id'][0];n=int(w['id'][1:]);b=B[c].get(n)
    if not b: res[w['id']]=(w['name'],None,'MISSINGROW');continue
    txt=re.sub(r'^\s*\d+\s+\d+\s*-\s*','',' '.join(x.strip() for x in b['left']))
    ok=norm(w['name']) in norm(txt) or norm(w['name'].replace(' ward',''))[:12] in norm(txt)
    res[w['id']]=(w['name'],' '.join(txt.split())[:70],'OK' if ok else 'DIFF')
json.dump(res,open(sys.argv[3],'w'),ensure_ascii=False,indent=0)
from collections import Counter;print(Counter(v[2] for v in res.values()))
for k,v in res.items():
    if v[2]!='OK': print(k,'|',v[0],'|',v[1])
