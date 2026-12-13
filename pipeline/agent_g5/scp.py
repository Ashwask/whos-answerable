import re,sys,json
L=[l.rstrip() for l in open(sys.argv[1]).read().replace('\f','\n').split('\n')]
num=re.compile(r'^\s*(\d{1,3})\s{2,}(.*?)\s*$|^\s*(\d{1,3})\s*$')
cost=re.compile(r'^(.*?)\s{3,}([\d,]+\.?\d*)\s*$')
rows=[];sector=None
def isnum(l): return bool(num.match(l))
idx=[i for i,l in enumerate(L) if l.strip()]
for k,i in enumerate(idx):
    l=L[i]; m=num.match(l)
    if not m: continue
    sl=m.group(1) or m.group(3); rest=(m.group(2) or '').strip()
    c=None; cm=cost.match(rest) if rest else None
    if cm: rest,c=cm.group(1).strip(),cm.group(2)
    elif re.fullmatch(r'[\d,]+\.?\d*',rest): c=rest; rest=''
    prev=L[idx[k-1]].strip() if k>0 else ''
    nxt=L[idx[k+1]].strip() if k+1<len(idx) else ''
    if not rest:
        a=prev if not isnum(L[idx[k-1]]) else ''
        b=nxt if (k+1<len(idx) and not isnum(L[idx[k+1]])) else ''
        rest=(a+' '+b).strip()
    rows.append({'sl':int(sl),'title':re.sub(r'\s+',' ',rest),'cost_cr':float(c.replace(',','')) if c else None})
json.dump(rows,sys.stdout,indent=0)
