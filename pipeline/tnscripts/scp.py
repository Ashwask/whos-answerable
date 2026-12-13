import re,sys,json
lines=open(sys.argv[1]).read().split('\n')
num=lambda l: re.match(r'^\s*(\d+)\s+(.*?)\s*([\d,]+\.\d+)\s*$',l)
rows=[];pend=[];skip=set()
for i,l in enumerate(lines):
    if i in skip: continue
    m=num(l)
    if m:
        t=m.group(2).strip()
        if not t:
            parts=pend[-1:] if pend else []
            j=i+1
            if j<len(lines) and lines[j].strip() and not num(lines[j]): parts.append(lines[j].strip()); skip.add(j)
            t=' '.join(parts)
        rows.append(dict(n=int(m.group(1)),title=t,cr=float(m.group(3).replace(',',''))));pend=[]
    else:
        s=l.strip()
        if s: pend.append(s)
        else: pend=[]
json.dump(rows,sys.stdout,indent=0)
