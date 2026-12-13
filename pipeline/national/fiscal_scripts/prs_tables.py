import re, html, sys
def tables(t):
    out=[]
    for m in re.finditer(r'<table.*?</table>',t,re.S):
        pre=re.sub(r'<[^>]+>',' ',t[max(0,m.start()-1500):m.start()]); pre=html.unescape(re.sub(r'\s+',' ',pre)).strip()[-200:]
        rows=[]
        for tr in re.findall(r'<tr.*?</tr>',m.group(0),re.S):
            cells=[html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',c))).strip() for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',tr,re.S)]
            rows.append(cells)
        out.append((pre,rows))
    return out
if __name__=='__main__':
    t=open(sys.argv[1]).read()
    for i,(pre,rows) in enumerate(tables(t)):
        print('=== T',i,'PRE:',pre[-150:])
        for r in rows[:40]: print('  ',' | '.join(r)[:220])
