import re,sys,pdfplumber; sys.path.insert(0,'.')
from c20 import *
f='../../../smartcities/raw/spv_saharanpur/saharanpursmartcity.com_pdf_outgoingproject.pdf'
src="https://saharanpursmartcity.com/pdf/outgoingproject.pdf"
P=[]
with pdfplumber.open(f) as pdf:
    for pg in pdf.pages:
        for tb in pg.extract_tables({"text_x_tolerance":1.2}):
            for r in tb:
                r=[(c or '').replace('\n',' ').strip() for c in r]
                if not r or not re.match(r'^\d+$',r[0]): continue
                if len(r)>=4 and re.match(r'UTT-',r[1]): title=r[2]; pid=r[1]; ben=r[3]
                else: title=r[1]; pid=None; ben=r[-1] if len(r)>2 else None
                if not title: continue
                t=title+(f" ({pid})" if pid else "")
                P.append(proj(t,src,status="Work order issued"))
print(len(P)); [print(p['title'],'|',p['sector']) for p in P[:5]+P[-5:]]
write("Saharanpur","saharanpur","UP","Saharanpur Smart City Limited","https://saharanpursmartcity.com/",P,["https://saharanpursmartcity.com/",src],"Rows from the SPV PDF 'Work Order issued Project' (status set from that PDF title). The linked 'Work Completed Project' PDF returned 404; no costs or contractors published.")
# rows after 43 from layout text (last page table not detected)
L=open(f.replace('.pdf','.txt')).read().split('\n')
i=[k for k,l in enumerate(L) if 'UTT-SAH-112' in l][0]+2
blocks=[];cur=[]
for l in L[i:]:
    if not l.strip():
        if cur: blocks.append(cur); cur=[]
        continue
    cur.append(l)
if cur: blocks.append(cur)
for b in blocks:
    groups=[];col=None
    for l in b:
        for m in re.finditer(r'\S+(?: \S+)*',l):
            st=m.start(); txt=m.group(0)
            if st<5 and re.fullmatch(r'\d+',txt): continue
            if st>=45: continue
            if col is None or abs(st-col)>3: groups.append([]); col=st
            groups[-1].append(txt)
    for g in groups: P.append(proj(' '.join(g),src,status="Work order issued"))
write("Saharanpur","saharanpur","UP","Saharanpur Smart City Limited","https://saharanpursmartcity.com/",P,["https://saharanpursmartcity.com/",src],"Rows from the SPV PDF 'Work Order issued Project' (status set from that PDF title). The linked 'Work Completed Project' PDF returned 404; no costs or contractors published.")
