import re, json, os, glob
from bs4 import BeautifulSoup
from fx import *
r=get('https://www.bmc.gov.in/public-disclosure/475',sub='works')
s=BeautifulSoup(r.text,'lxml')
docs=[]
for a in s.find_all('a',href=True):
  t=clean(a.get_text(' '))
  if 'cms.bhubaneswarone.in' in a['href'] and re.search(r'standing committee|corporation',t,re.I) and re.search(r'2025|2026',t):
    docs.append((t,a['href']))
AMT=r'Rs\.?\s*([\d,]{4,}(?:\.\d+)?)\s*/?-?'
ROW=re.compile(r'^\W*(\d{1,3}[.,]\s+)?(.*?)\s*'+AMT+r'\s+'+AMT+r'\s+(.+?)\s+(-?\d{1,2}(?:\.\d{1,2})?)\s*%?\s*$')
out=[]
for i,(title,url) in enumerate(docs):
  d=f'{D}/ocr/bmc_{i:02d}'
  if not os.path.isdir(d): continue
  mm=re.search(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s*(20\d\d)',title)
  for f in sorted(glob.glob(d+'/p-*.ocr.txt')):
    pg=int(re.search(r'p-(\d+)',f).group(1))
    lines=open(f,errors='ignore').read().split('\n')
    cur=None
    for ln in lines:
      m=ROW.match(ln)
      if m and (not re.search(r'[A-Za-z]{3}',m.group(5)) or re.search(r'level|skilled|community',ln,re.I)): m=None
      if m:
        cur={'body':'Bhubaneswar Municipal Corporation','st_abbr':'OD','title':clean(m.group(2)),'estimate_rs':float(m.group(3).replace(',','')),'amount':float(m.group(4).replace(',','')),'contractor':clean(m.group(5)),'tender_pct_less':m.group(6),'date':f'{mm.group(2)}-{mm.group(1)}' if mm else None,'doc_title':title,'doc_url':url,'page':pg,'status':'official','extraction':'OCR (tesseract eng) of scanned resolution; verify on the cited page','ward':None,'file_no':None}
        out.append(cur); continue
      if cur:
        if re.match(r'^\s*\d{1,3}[.,]\s',ln) or not ln.strip():
          if not ln.strip(): continue
          cur=None; continue
        w=re.search(r'W(?:ar)?d\.?\s*No\.?\s*-?\s*(\d{1,3})',ln)
        if w and not cur['ward']: cur['ward']=int(w.group(1))
        fno=re.search(r'File No\.?\s*-?\s*(\S+)',ln)
        if fno: cur['file_no']=fno.group(1); cur=None; continue
        if len(cur['title'])<300 and not re.search(r'Rs\.',ln): cur['title']=clean(cur['title']+' '+re.sub(r'\s{2,}.*','',ln.strip()))
for o in out:
  if o['ward'] is None:
    w=re.search(r'W(?:ar)?d\.?\s*No\.?\s*-?\s*(\d{1,3})',o['title'])
    if w: o['ward']=int(w.group(1))
for o in out:
  o['ocr_low_confidence']=bool(re.search(r'Rs|\d|\|',o['contractor']) or re.search(r'\|',o['title']) or len(o['title'])<15)
  o['date']=o['date'] and o['date'].replace('-January','-01').replace('-February','-02').replace('-March','-03').replace('-April','-04').replace('-May','-05').replace('-June','-06').replace('-July','-07').replace('-August','-08').replace('-September','-09').replace('-October','-10').replace('-November','-11').replace('-December','-12')
  o['date_note']='month of the resolution compilation'
save('works_docs_OD.json',out)
print(len(out),len(set(o['doc_url'] for o in out)),out[:3])
