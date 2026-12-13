import re,html,json,sys,os
d=sys.argv[1]
def txt(s):
    t=re.sub(r'<script.*?</script>',' ',s,flags=re.S); t=re.sub(r'<style.*?</style>',' ',t,flags=re.S)
    t=html.unescape(re.sub(r'<[^>]+>',' ',t)); return re.sub(r'\s+',' ',t)
def rs(x): return int(x.replace(',','')) if x else None
res={}
for f in sorted(os.listdir(d)):
    m=re.match(r'c(\d+)\.html',f)
    if not m: continue
    s=open(os.path.join(d,f),encoding='utf-8',errors='ignore').read(); t=txt(s)
    r={'id':m.group(1)}
    h=re.search(r'Karnataka 2023 (.+?) \((Winner)\) (.+?) \((.+?)\) Party: (\S+)',t)
    r['head']=h.groups() if h else re.search(r'Karnataka 2023 (.{0,80})',t).group(1)
    r['ncases']=re.search(r'Number of Criminal Cases: (\d+)',t)
    r['ncases']=int(r['ncases'].group(1)) if r['ncases'] else None
    a=re.search(r'Assets: Rs ([\d,]+)',t); r['assets']=rs(a.group(1)) if a else None
    l=re.search(r'Liabilities: (Rs ([\d,]+)|Nil)',t); r['liab']=(rs(l.group(2)) if l.group(2) else 0) if l else None
    e=re.search(r'Educational Details Category: (.+?) Details of PAN',t); r['edu']=e.group(1).strip() if e else None
    o=re.search(r'Other Elections Declaration in Declared Assets Declared Cases (.+?) Click here',t)
    r['other']=re.findall(r'(\w[\w ]*? \d{4}) Rs([\d,]+)',o.group(1)) if o else []
    b=re.search(r'Brief Details of IPC / BNS (.+?) Cases where Pending',t)
    r['brief']=re.findall(r'\((?:IPC|BNS) Section-([^)]+)\)',b.group(1)) if b else []
    p=re.search(r'Cases where Pending (.+?) Cases where Convicted',t); r['pending_txt']=p.group(1)[:3000] if p else None
    c=re.search(r'Cases where Convicted (.+?) Disclaimer',t); r['conv_txt']=c.group(1)[:800] if c else None
    res[r['id']]=r
json.dump(res,open(os.path.join(d,'parsed.json'),'w'),indent=1,default=str)
for k,r in res.items():
    print(k,r['head'],r['ncases'],r['assets'],r['liab'],r['edu'],r['other'],r['brief'])
