import re,glob,json,os
O='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/fc15_ulb/raw/ocr/CG'
RX=re.compile(r'^\s*(\d{1,3})[\W_]{0,5}[IJl1]?\s*((?:N\s*N|N\s*P|NP|NN)\.?\s*[A-Za-z][A-Za-z .()\-]*?)\s+(\d{1,5}[.,]\d{2})[\s\-]+\S*\d{6,}')
out={}
for doc in sorted(os.listdir(O)):
    rows={}
    for f in sorted(glob.glob(f'{O}/{doc}/p-*.txt')):
        pg=int(re.search(r'p-(\d+)',f).group(1))
        for line in open(f):
            m=RX.match(line)
            if m:
                sl=int(m.group(1)); nm=re.sub(r'\s+',' ',m.group(2)).strip()
                amt=float(m.group(3).replace(',','.'))
                rows[sl]=(nm,amt,pg)
    out[doc]=rows
    miss=[i for i in range(1,163) if i not in rows]
    print(doc,len(rows),'sum lakh',round(sum(r[1] for r in rows.values()),2),'missing',miss)
json.dump(out,open(O+'/../cg_rows.json','w'),ensure_ascii=False)
