import subprocess,re,time,sys,json
urls=sys.argv[2:];outdir=sys.argv[1];res={}
for u in urls:
    fn=outdir+'/'+re.sub(r'\W','_',u)[8:90]+'.html'
    c=subprocess.run(['curl','-sL','-m','40','-A','Mozilla/5.0 (Macintosh) accountability-research','-o',fn,'-w','%{http_code}',u],capture_output=True,text=True).stdout
    t=open(fn,errors='ignore').read() if c else ''
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S);t=re.sub(r'<[^>]+>',' ',t);t=re.sub(r'&[#\w]+;',' ',t);t=re.sub(r'\s+',' ',t)
    m=[t[max(0,x.start()-200):x.start()+250] for x in re.finditer(r'(?i)deputy commissioner',t)]
    m=[s for s in m if re.search(r'IAS|I\.A\.S|Shri|Smt|Dr',s)][:2]
    dates=re.findall(r'(?i)(?:working since|since|duration|from|joined|date of joining)[^.]{0,60}?\d{1,2}[-/.]\d{1,2}[-/.]\d{2,4}',t)[:4]
    print('##',u,c,'\n  ',m[:1],'\n   dates',dates,flush=True)
    time.sleep(2)
