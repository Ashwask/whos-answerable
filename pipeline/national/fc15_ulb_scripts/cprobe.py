import sys,re,html,urllib.parse
sys.path.insert(0,'/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/fc15_ulb_scripts')
from cget import get
url=sys.argv[1]; pat=sys.argv[2] if len(sys.argv)>2 else r'(?i)finance commission|15th|xv|fc|वित्त आयोग|वित्त|ಹಣಕಾಸು|आयोग'
try: t=get(url).decode('utf-8','ignore')
except Exception as e: print('ERR',e); sys.exit()
t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
print('len',len(t), re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',t))[:200])
seen=set()
for a,b in re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',t,flags=re.S):
    tx=html.unescape(re.sub(r'\s+',' ',re.sub('<[^>]+>','',b))).strip()
    if re.search(pat,tx+' '+a):
        u=urllib.parse.urljoin(url,a)
        if u in seen: continue
        seen.add(u); print(u,'|',tx[:140])
