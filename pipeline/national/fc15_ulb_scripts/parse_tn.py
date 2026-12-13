import re,glob,json,os,sys
O='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/fc15_ulb/raw/ocr/TN'
ROW=re.compile(r'^\W{0,4}(\d{1,3})\s*[\W_]{0,4}\s*[ijl]?([A-Za-z][A-Za-z .\'()&\-]*?)[\s|{\[\]:;]+(\d[\d ,.\'`]{3,}\d)\W*$')
def amt(s):
    d=re.sub(r'\D','',s); return int(d) if d else None
def parse(doc):
    st=dict(grant=None,fy=None,inst=('2nd' if '2nd' in doc else '1st' if '1st' in doc else None),roc=None,date=None,sect=None)
    rows=[]; heads=[]
    files=sorted(glob.glob(f'{O}/{doc}/p-*.txt'),key=lambda f:int(re.search(r'p-(\d+)',f).group(1)))
    for f in files:
        pg=int(re.search(r'p-(\d+)',f).group(1))
        txt=open(f).read()
        for line in txt.splitlines():
            l=line.strip()
            m=re.search(r'Roc\.?\s*No\.?\s*([0-9]+\s*/\s*20\d\d\s*/\s*\w+)',l)
            if m: st['roc']=re.sub(r'\s','',m.group(1)); heads.append(dict(page=pg,roc=st['roc']))
            m=re.search(r'Date[d:.\s]*\s*(\d{1,2}[./-]\d{1,2}[./-]20\d\d)',l)
            if m and heads and 'date' not in heads[-1]: st['date']=m.group(1); heads[-1]['date']=m.group(1)
            if re.search(r'(?i)un\s*-?\s*tied|untied',l): st['grant']='untied'
            elif re.search(r'(?i)\btied\b',l) and re.search(r'(?i)grant|cfc|non-?million',l): st['grant']='tied'
            m=re.search(r'(20\d\d)\s*[-–]\s*(20)?(\d\d)\b',l)
            if m and re.search(r'(?i)year|for the|grant',l): st['fy']=f"{m.group(1)}-{m.group(3)}"
            m=re.search(r'(?i)\b(1|2|I|II)\s*(st|nd|°|"|\*\*)?\s*install?ment',l)
            if m and m.group(1) in ('1','I','2','II'): st['inst']={'1':'1st','I':'1st','2':'2nd','II':'2nd'}[m.group(1)] if m.group(1) in ('1','I','2','II') else None
            m=re.search(r'(?i)ann?e[xu]{1,2}re?\s*[-:.]?\s*([Il|1]{1,3})\b',l)
            if m:
                st['sect']={1:'corp',2:'mun',3:'cb'}.get(len(m.group(1).replace('1','I')),None); st['last']=0
                continue
            if re.search(r'(?i)corporations?\b',l) and re.search(r'(?i)annex|sixteen|grant\)|to the|name of',l) and not re.search(r'(?i)municipalities',l): st['sect']='corp'
            if re.search(r'(?i)municipalities',l) and re.search(r'(?i)annex|grant|to the|name of',l) and not re.search(r'(?i)corporations',l): st['sect']='mun'
            if re.search(r'(?i)cantonment',l) and re.search(r'(?i)annex|grant',l) and not re.search(r'(?i)corporations|municipalities',l): st['sect']='cb'
            if re.search(r'(?i)^total\b|\btotal\s+[\d]',l):
                m=re.search(r'(\d[\d ,.]{4,}\d)',l)
                if m: rows.append(dict(kind='TOTAL',amount=amt(m.group(1)),page=pg,**{k:st[k] for k in ('grant','fy','inst','roc','date','sect')}))
                continue
            m=ROW.match(l)
            if m:
                nm=re.sub(r'\s+',' ',m.group(2)).strip(' .|')
                if re.search(r'(?i)region|total|name of',nm): continue
                sl=int(m.group(1))
                if sl==1 and st.get('last',0)>5 and st['sect'] in ('corp','mun'): st['sect']={'corp':'mun','mun':'cb'}[st['sect']]
                st['last']=sl
                rows.append(dict(kind='row',sl=int(m.group(1)),name=nm,amount=amt(m.group(3)),page=pg,**{k:st[k] for k in ('grant','fy','inst','roc','date','sect')}))
    return rows,heads
if __name__=='__main__':
    for doc in sys.argv[1:]:
        rows,heads=parse(doc)
        print('##',doc,heads)
        from collections import defaultdict
        g=defaultdict(list)
        for r in rows:
            if r['kind']=='row': g[(r['grant'],r['fy'],r['inst'],r['sect'])].append(r)
        for k,v in g.items(): print(k,len(v),sum(x['amount'] for x in v), 'max sl',max(x['sl'] for x in v))
        for r in rows:
            if r['kind']=='TOTAL': print('  TOTAL',r['grant'],r['sect'],r['amount'],'p',r['page'])
