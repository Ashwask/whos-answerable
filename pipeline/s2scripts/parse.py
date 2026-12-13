import re,html,json,sys
def clean(x):
    x=re.sub(r'<[^>]+>',' ',x); return re.sub(r'\s+',' ',html.unescape(x)).strip()
def num(x):
    m=re.search(r'Rs\s*([\d,]+)',x); return int(m.group(1).replace(',','')) if m else None
def parse(path):
    s=open(path,encoding='utf-8',errors='ignore').read()
    s=re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S)
    d={}
    m=re.search(r'<title>(.*?)</title>',s,re.S); d['title']=clean(m.group(1)) if m else ''
    t=clean(s)
    d['winner']='(Winner)' in t
    m=re.search(r'Assets:\s*(Rs [\d,]+)',t); d['assets']=num(m.group(1)) if m else None
    m=re.search(r'Liabilities:\s*(Rs [\d,]+)',t); d['liab']=num(m.group(1)) if m else None
    m=re.search(r'Number of Criminal Cases:\s*(\d+)',t); d['ncases']=int(m.group(1)) if m else None
    m=re.search(r'Educational Details\s*Category:\s*(.*?)\s*Details of PAN',t); d['edu']=m.group(1) if m else None
    m=re.search(r'Declared Cases\s*(.*?)\s*Click here for more',t)
    d['prev']=re.findall(r'((?:Lok Sabha|Karnataka|Rajya Sabha)[^R]*?)\s*Rs\s*([\d,]+)',m.group(1)) if m else []
    # pending
    i=s.find('Cases where Pending'); j=s.find('Cases where Convicted')
    rows=[]
    if i>0:
        for tr in re.findall(r'<tr.*?</tr>',s[i:j],re.S):
            tds=[clean(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)]
            if tds and tds[0].isdigit(): rows.append(tds)
    d['pending_rows']=rows
    k=s.find('Details of Immovable',j) if j>0 else -1
    conv=[]
    for tr in re.findall(r'<tr.*?</tr>',s[j:j+20000].split('Disclaimer')[0],re.S):
        tds=[clean(x) for x in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)]
        if tds and tds[0].isdigit(): conv.append(tds)
    d['conv_rows']=conv
    return d
if __name__=='__main__':
    for p in sys.argv[1:]:
        print(p, json.dumps(parse(p),ensure_ascii=False))
