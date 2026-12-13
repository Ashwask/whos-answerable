import json,sys,time,urllib.request,datetime
S='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/'
old=json.load(open(S+'net/allmp.json'))
reqs=[(x['post'],x['when']) for x in old if x.get('url','').endswith('getTilesData') and x['when']!='init']
seen=set(); out=[]; diffs=[]
oldb={x['post']:x['body'] for x in old if x.get('url','').endswith('getTilesData')}
U='https://mplads.mospi.gov.in/rest/PreLoginDashboardData/getTilesData'
for post,when in reqs:
    if post in seen or post.endswith(',0,0,1"}') or '"0,0,0' in post: continue
    seen.add(post)
    r=urllib.request.Request(U,data=post.encode(),headers={'User-Agent':'whos-answerable-civic/0.1 (transparency research)','Content-Type':'application/json','Referer':'https://mplads.mospi.gov.in/digigov/dashboard.html'})
    for a in range(4):
        try: resp=urllib.request.urlopen(r,timeout=60); raw=resp.read(); body=raw.decode('utf-8') if raw.isascii() else raw.decode('latin-1'); st=resp.status; break
        except Exception as e: print('err',e,file=sys.stderr); time.sleep(5*(a+1)); body=None; st=None
    out.append({'url':U,'post':post,'status':st,'body':body,'when':when,'fetched':datetime.datetime.now(datetime.timezone.utc).isoformat()})
    def norm(b):
        try: d=json.loads(b); return {k:[str(v).replace('�','').replace('₹','').strip() for v in vv] if isinstance(vv,list) and k!='Current Tenure' else vv for k,vv in d.items()}
        except Exception: return b
    if norm(body)!=norm(oldb.get(post,'')): diffs.append(when)
    time.sleep(1.2)
json.dump(out,open(S+'fresh/mplads_ka/esakshi_tiles_ka_2026-12-12.json','w'),ensure_ascii=False)
print(len(out),'changed vs 11 Dec capture:',len(diffs)); print(diffs)
