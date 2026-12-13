import json, sys, time, urllib.request, urllib.parse, datetime
UA='whos-answerable-civic/0.1 (transparency research)'
def search(q, limit=100, extra=None):
    p={'query':q,'limit':limit,'offset':0}
    if extra: p.update(extra)
    u='https://www.data.gov.in/backend/dmspublic/v1/resources?'+urllib.parse.urlencode(p)
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=60))
    return d
if __name__=='__main__':
    out=open(sys.argv[2],'a') if len(sys.argv)>2 else None
    for q in sys.argv[1].split('|'):
        d=search(q)
        print('##',q,d.get('total'))
        for r in d['data']['rows']:
            ch=datetime.datetime.utcfromtimestamp(r['changed'][0]).strftime('%Y-%m-%d')
            print(ch, r['uuid'][0], r.get('is_api_available',['?'])[0], '|', r['title'][0][:150], '|', (r.get('cdos_state_ministry') or [''])[0][:40])
            if out: out.write(json.dumps({'q':q,**{k:r.get(k) for k in ['uuid','title','changed','is_api_available','datafile','catalog_title','node_alias','cdos_state_ministry']}})+'\n')
        time.sleep(1.2)
