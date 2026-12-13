import sys,re,html,time,subprocess,hashlib,os
UA="whos-answerable-civic/0.1 (transparency research)"
out=sys.argv[1]; n=int(sys.argv[2]) if len(sys.argv)>2 else 900
skipto=sys.argv[3] if len(sys.argv)>3 else None
for u in sys.stdin.read().split():
    f=os.path.join(out,hashlib.md5(u.encode()).hexdigest()+'.html')
    r=subprocess.run(['curl','-sL','-m','30','-A',UA,'-o',f,'-w','%{http_code}',u],capture_output=True,text=True)
    time.sleep(1.1)
    try: t=open(f,encoding='utf-8',errors='ignore').read()
    except: t=''
    title=re.search(r'<title[^>]*>(.*?)</title>',t,re.S)
    t2=re.sub(r'<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<header.*?</header>','',t,flags=re.S)
    s=html.unescape(re.sub(r'<[^>]+>',' ',t2)); s=re.sub(r'\s+',' ',s)
    i=0
    if skipto:
        for k in skipto.split('|'):
            j=s.find(k)
            if j>=0: i=j;break
    print('####',r.stdout,u,'|',html.unescape(title.group(1).strip()) if title else '')
    print(s[i:i+n]);print()
