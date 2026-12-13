import sys,glob,os
# Reassemble OCR tsv into reading-order lines (group by y within tolerance)
d=sys.argv[1]; out=[]
for f in sorted(glob.glob(d+'/p*.tsv')):
    rows=[]
    for l in open(f):
        p=l.rstrip('\n').split('\t',3)
        if len(p)==4: rows.append((float(p[0]),float(p[1]),float(p[2]),p[3]))
    rows.sort()
    lines=[];cur=[];y0=None
    for r in rows:
        if y0 is None or abs(r[0]-y0)<0.006: cur.append(r); y0=r[0] if y0 is None else y0
        else: lines.append(cur); cur=[r]; y0=r[0]
    if cur: lines.append(cur)
    out.append(f'===== PAGE {os.path.basename(f)[1:4]}')
    for L in lines: out.append(' | '.join(x[3] for x in sorted(L,key=lambda x:x[1])))
open(d+'.txt','w').write('\n'.join(out))
