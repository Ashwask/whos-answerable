import sys, json, re
sys.path.insert(0, sys.argv[1]); from common import *
F=sys.argv[2]
man=json.load(open(F+'/raw/mopr_ro_manifest.json'))
orders=[]
for m in man:
    tx=open(F+'/'+m['ocr']).read()
    flat=re.sub(r'\s+',' ',tx)
    am=re.search(r'total of Rs\.? ?([\d,]+\.?\d*) ?lakh',flat,re.I)
    rn=re.search(r'RLB Release No\.? ?([\w/\-]+)',flat)
    t=m['title']
    fy=re.search(r'FY ?(\d{4}) ?-(\d{2})',t)
    comp='untied' if re.search(r'untied',t,re.I) else ('tied' if re.search(r'tied',t,re.I) else None)
    inst=re.findall(r'(1st|2nd|2 nd|withheld)',t,re.I)
    o={"title":t,"listed_date":m['date'],"states":m['states'],"grant":comp,"fy":f"{fy.group(1)}-{fy.group(2)}" if fy else None,
       "instalments":[x.replace(' ','').lower() for x in inst],"total_lakh":num(am.group(1)) if am else None,"total_cr":round(num(am.group(1))/100,2) if am and num(am.group(1)) else None,
       "release_no":rn.group(1) if rn else None,"pdf":m['pdf'],"doc":m['file'],"sha256":m['sha256'],"ocr_note":"amount read by OCR from scanned order; verify against PDF"}
    orders.append(o)
ok=sum(1 for o in orders if o['total_lakh']); print(len(orders),"with amount",ok)
json.dump(orders,open(F+'/raw/mopr_ro_parsed.json','w'),indent=0)
