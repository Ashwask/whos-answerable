import sys, os, re, time, urllib.request, ssl, hashlib, urllib.parse
UA="whos-answerable-civic/0.1 (transparency research)"
BASE="/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/raw"
slug, url = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv)>3 else "links"
d=os.path.join(BASE,"spv_"+slug); os.makedirs(d,exist_ok=True)
time.sleep(1)
req=urllib.request.Request(url,headers={"User-Agent":UA})
try:
    r=urllib.request.urlopen(req,timeout=30); data=r.read(); final=r.geturl()
except Exception as e:
    print("ERR",e); sys.exit(1)
name=re.sub(r'[^A-Za-z0-9._-]','_',url.split('//',1)[1])[:150]
p=os.path.join(d,name); open(p,'wb').write(data)
print("SAVED",p,len(data),final)
if mode=="links":
    t=data.decode('utf-8','ignore')
    seen=set()
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',t,re.S|re.I):
        h=urllib.parse.urljoin(final,m.group(1)); txt=re.sub(r'<[^>]+>|\s+',' ',m.group(2)).strip()
        if h in seen: continue
        seen.add(h)
        if len(sys.argv)>4 and not re.search(sys.argv[4],h+' '+txt,re.I): continue
        print(txt[:60],'|',h)
