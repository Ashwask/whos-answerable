import pdfplumber, json, sys, re
p=sys.argv[1]
out=[]
with pdfplumber.open(p) as pdf:
    for i,pg in enumerate(pdf.pages):
        txt=pg.extract_text() or ''
        for t in pg.extract_tables():
            out.append({'page':i+1,'head':txt[:200],'rows':t})
json.dump(out,open(sys.argv[2],'w'),indent=0,ensure_ascii=False)
for o in out: print(o['page'],len(o['rows']),o['rows'][0][:5] if o['rows'] else None)
