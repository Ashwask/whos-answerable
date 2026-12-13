import json,subprocess,concurrent.futures as cf
urls=list(json.load(open('all_sources.json')))
def chk(u):
    try:
        c=subprocess.run(['curl','-s','-o','/dev/null','-L','-m','20','-A','Mozilla/5.0 (link check; research prototype)','-w','%{http_code}',u],capture_output=True,text=True,timeout=30).stdout.strip()
    except Exception: c='ERR'
    return u,c or 'ERR'
with cf.ThreadPoolExecutor(6) as ex: res=dict(ex.map(chk,urls))
json.dump(res,open('linkcheck.json','w'),indent=0)
import collections; print(collections.Counter(res.values()).most_common())
bad=collections.Counter(u.split('/')[2] for u,c in res.items() if c!='200'); print('non-200 by domain',bad.most_common(15))
