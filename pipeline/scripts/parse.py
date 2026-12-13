import re,sys,json
base=sys.argv[1]
ab={'Bharatiya Janata Party':'BJP','Indian National Congress':'INC','Janata Dal (Secular)':'JD(S)'}
def name(s):
    s=re.sub(r'<ref.*','',s).strip().lstrip('|').strip()
    m=re.match(r'\[\[([^|\]]+)(?:\|([^\]]+))?\]\]',s)
    return (m.group(2) or m.group(1)) if m else s
out={}
for y,start in [('2009','==List of elected MPs=='),('2014',None),('2019',None),('2024',None)]:
    L=open(f'{base}/ge{y}.txt').read().split('\n')
    # find the table with '!1' rows following 'Winner' header: use row markers
    rows={}
    for i,l in enumerate(L):
        m=re.match(r'^!\s*(\d+)\s*$',l)
        if m and i+1<len(L) and 'Lok Sabha constituency' in L[i+1]:
            n=int(m.group(1))
            seat=re.search(r'\|([^\]|]+)\]\]',L[i+1]).group(1)
            j=i+2
            if re.match(r'^\|\s*[\d.]+\s*\{\{',L[j]): j+=1
            w=name(L[j])
            party=None
            for k in range(j+1,j+4):
                pm=re.search(r'(?:Party color cell|party name with colour)\|([^}]+)\}\}',L[k])
                if pm: party=ab.get(pm.group(1).strip(),pm.group(1).strip());break
            if not w.startswith("{{") and not re.search(r"%|rowspan",w) and party: rows.setdefault(n,(seat,w,party))
    out[y]=rows
for n in range(1,29):
    print(n,' | '.join(f"{y}:{out[y].get(n)}" for y in out))
json.dump({y:{n:v for n,v in r.items()} for y,r in out.items()},open(f'{base}/parsed.json','w'),indent=1)
