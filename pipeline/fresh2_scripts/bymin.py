import json, sys, time, urllib.request, urllib.parse, datetime
UA='whos-answerable-civic/0.1 (transparency research)'
m=sys.argv[1]; q=sys.argv[2] if len(sys.argv)>2 else None; n=int(sys.argv[3]) if len(sys.argv)>3 else 100
p={'filters[cdos_state_ministry]':m,'limit':n,'offset':0,'sort[changed]':'desc'}
if q: p['query']=q
u='https://www.data.gov.in/backend/dmspublic/v1/resources?'+urllib.parse.urlencode(p)
d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=60))
print('##',m,q,d.get('total'))
with open('fresh2/_dl/catalog.jsonl','a') as f:
  for r in d['data']['rows']:
    f.write(json.dumps(r)+'\n')
    ch=datetime.datetime.fromtimestamp(r['changed'][0],datetime.UTC).strftime('%Y-%m-%d')
    print(ch, r['uuid'][0], r.get('is_api_available',['?'])[0], '|', r['title'][0][:140])
