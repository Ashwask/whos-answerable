# Parse UP DLB annexure tables (English; text layer or tesseract). Rows: Sno District ULB Amount [account IFSC branch] -- account/IFSC/branch dropped.
import re,sys,json
FIX=str.maketrans({'t':'1','l':'1','L':'1','r':'1','I':'1',']':'1','i':'1','s':'5','S':'5','O':'0','o':'0','B':'8','g':'9','z':'2','Z':'2'})
AMT=re.compile(r'(?<![\w,.])([\dtlLrIisSOoBgzZ\]]{1,3}(?:[,.] ?[\dtlLrIisSOoBgzZ\]]{2})*[,.] ?[\dtlLrIisSOoBgzZ\]]{3})(?![\w,])')
def amt(s):
    s=s.replace(' ','').translate(FIX); s=s.replace('.',',')
    if not re.fullmatch(r'\d{1,3}(,\d{2})*,\d{3}',s): return None
    return int(s.replace(',',''))
SEC=[(re.compile(r'(?i)nagar\s*palika\s*parishad|\bNPP\b'),'mun'),(re.compile(r'(?i)nagar\s*panchayat'),'np'),(re.compile(r'(?i)^\W*cant+\W*$|^\s*Cantt\s*$'),'cb'),(re.compile(r'(?i)nagar\s*nigam|municipal corporation'),'corp')]
def parse(text,start='corp'):
    sec=start; rows=[]; totals=[]; pend=''
    for raw in text.splitlines():
        line=raw.rstrip()
        if not line.strip(): continue
        st=line.strip()
        if re.search(r'(?i)grand\s*total',st):
            m=AMT.search(st); totals.append(('grand',amt(m.group(1)) if m else None)); continue
        if re.match(r'(?i)^\W*total\b',st) or re.match(r'(?i)^\s{5,}total',line):
            m=AMT.search(st); totals.append((sec,amt(m.group(1)) if m else None)); continue
        hit=False
        for rx,k in SEC:
            if rx.search(st) and not AMT.search(st) and len(st)<60: sec=k; hit=True; break
        if hit: pend=''; continue
        m=AMT.search(line)
        if m:
            before=line[:m.start()].strip()
            if not re.match(r'^\W*[\dtlLrIa\]]{1,3}\b',before) and pend: before=(pend+' '+before).strip()
            mm=re.match(r'^\W*([\dtlLrIa\]]{1,3})\.?\s+(.*)$',before)
            sno,rest=(mm.group(1),mm.group(2)) if mm else ('',before)
            parts=re.split(r'\s{2,}',rest.strip())
            dist=parts[0] if len(parts)>1 else ''
            name=' '.join(parts[1:]) if len(parts)>1 else parts[0]
            rows.append(dict(sec=sec,sno=sno,district=dist,name=name,amount=amt(m.group(1)),raw=m.group(1)))
            pend=''
        else:
            if re.match(r'^\W*[\dtlLrIa\]]{1,3}\b\s+\S',st) or len(st)<40: pend=st if not re.search(r'(?i)annexure|district|ifs|account|branch|sno',st) else ''
    return rows,totals
if __name__=='__main__':
    t=open(sys.argv[1]).read(); r,tt=parse(t)
    from collections import defaultdict
    s=defaultdict(int); n=defaultdict(int); bad=0
    for x in r:
        if x['amount'] is None: bad+=1; continue
        s[x['sec']]+=x['amount']; n[x['sec']]+=1
    print(dict(n),dict(s),'bad',bad); print(tt)
