import sys,re,html,subprocess
u=sys.argv[1]; pats=sys.argv[2:]
h=subprocess.run(["curl","-s","-L","-m","40","-A","whos-answerable-civic/0.1 (transparency research)",u],capture_output=True).stdout.decode('utf8','replace')
t=re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S|re.I)
title=re.search(r'<title[^>]*>(.*?)</title>',h,re.S|re.I)
t=html.unescape(re.sub(r'<[^>]+>',' ',t)); t=re.sub(r'\s+',' ',t)
print('LEN',len(t),'|',(title.group(1).strip()[:100] if title else ''))
for p in pats:
    for m in list(re.finditer(p,t,re.I))[:3]: print('  >',t[max(0,m.start()-200):m.end()+150])
