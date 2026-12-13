import json,sys,time,urllib.request,urllib.parse
UA='whos-answerable-civic/0.1 (transparency research)'
q=sys.argv[1]; out=sys.argv[2]; maxn=int(sys.argv[3]) if len(sys.argv)>3 else 1000
rows=[];off=0
while off<maxn:
    u='https://www.data.gov.in/backend/dmspublic/v1/resources?'+urllib.parse.urlencode({'query':q,'size':100,'offset':off})
    for a in range(4):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=90));break
        except Exception as e: print('err',e,file=sys.stderr);time.sleep(5*(a+1))
    r=d['data']['rows']
    if not r: break
    for x in r:
        rows.append({k:(x.get(k) or [None])[0] for k in ['title','uuid','datafile','note','published_date','catalog_title','is_api_available','file_format']})
    off+=100; print(off,d['total'],file=sys.stderr); time.sleep(1.2)
json.dump(rows,open(out,'w'))
