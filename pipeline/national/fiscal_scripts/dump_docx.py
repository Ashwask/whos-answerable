import sys, docx
d = docx.Document(sys.argv[1])
# iterate body in order: paragraphs and tables
from docx.table import Table
from docx.text.paragraph import Paragraph
body = d.element.body
ti=0; last=[]
for ch in body.iterchildren():
    tag = ch.tag.split('}')[1]
    if tag=='p':
        t=Paragraph(ch,d).text.strip()
        if t: last.append(t); last=last[-3:]
    elif tag=='tbl':
        tb=Table(ch,d)
        hdr=' | '.join(c.text.strip().replace('\n',' ') for c in tb.rows[0].cells)[:200]
        print(f"T{ti} rows={len(tb.rows)} ctx={' // '.join(last)[:250]} HDR={hdr}")
        ti+=1; last=[]
