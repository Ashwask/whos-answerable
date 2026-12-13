import sys, docx
d=docx.Document(sys.argv[1]); 
from docx.table import Table
from docx.text.paragraph import Paragraph
tbls=[ch for ch in d.element.body.iterchildren() if ch.tag.endswith('}tbl')]
for i in map(int,sys.argv[2:]):
    tb=Table(tbls[i],d); print('=== T',i)
    for r in tb.rows:
        cells=[]; prev=None
        for c in r.cells:
            if c._tc is prev: continue
            prev=c._tc; cells.append(c.text.strip().replace('\n',' '))
        print(' | '.join(cells))
