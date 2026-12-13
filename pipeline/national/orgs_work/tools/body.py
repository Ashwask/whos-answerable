import sys,re,html,glob,hashlib,os
d=sys.argv[1]; n=int(sys.argv[2])
for u in sys.stdin.read().split():
    f=os.path.join(d,hashlib.md5(u.encode()).hexdigest()+'.html')
    t=open(f,encoding='utf-8',errors='ignore').read()
    m=re.search(r'<(article|main)[^>]*>(.*?)</\1>',t,re.S) or re.search(r'class="[^"]*(entry-content|elementor-widget-theme-post-content|page-content)[^"]*"(.*)',t,re.S)
    b=m.group(2) if m else t
    b=re.sub(r'<script.*?</script>|<style.*?</style>|<nav.*?</nav>','',b,flags=re.S)
    s=html.unescape(re.sub(r'<[^>]+>',' ',b)); s=re.sub(r'\s+',' ',s)
    print('####',u); print(s[:n]); print()
