import re,sys,urllib.parse,html
sys.path.insert(0,'.')
from get import get
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/fc15_ulb'
url='https://uad.cg.gov.in/Home_Pages/14th_15th_Finance.aspx'
t=open(B+'/raw/cg_fc.html',errors='ignore').read()
form={}
for n,v in re.findall(r'<input type="hidden" name="([^"]+)" id="[^"]*" value="([^"]*)"',t): form[n]=html.unescape(v)
for ctl,out in [('gdView$ctl364$lnkDownload','CG_1029_untied_2023-24.pdf'),('gdView$ctl365$lnkDownload','CG_1031_tied_2023-24.pdf')]:
    f=dict(form); f[ctl+'.x']='10'; f[ctl+'.y']='10'
    b=get(url,data=urllib.parse.urlencode(f).encode(),headers={'Content-Type':'application/x-www-form-urlencoded','Referer':url})
    print(out,len(b),b[:8])
    if b[:4]==b'%PDF': open(B+'/docs/CG/'+out,'wb').write(b)
