import json,subprocess,re,time,sys
d=json.load(open(sys.argv[1]))
out={}
for x in d['deputy_commissioners']:
    u=x['source'];fn=re.sub(r'\W','_',x['district'])+'.html'
    r=subprocess.run(['curl','-sL','-m','40','-A','Mozilla/5.0 (Macintosh) accountability-research','-o',fn,'-w','%{http_code}',u],capture_output=True,text=True)
    try:t=open(fn,errors='ignore').read()
    except: t=''
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S);t=re.sub(r'<[^>]+>',' ',t);t=re.sub(r'\s+',' ',t)
    hits=[t[max(0,m.start()-150):m.start()+150] for m in re.finditer(r'Deputy Commissioner|District Magistrate|Collector',t)][:6]
    lu=re.findall(r'Last Updated:\s*[\d.]+',t)
    out[x['district']]={'url':u,'code':r.stdout,'hits':hits,'lu':lu}
    print(x['district'],r.stdout,lu,flush=True)
    time.sleep(2)
json.dump(out,open('../scripts/fetch_out.json','w'),indent=1,ensure_ascii=False)
