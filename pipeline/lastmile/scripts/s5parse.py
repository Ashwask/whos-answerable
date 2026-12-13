import re,html,sys,glob,os
d=sys.argv[1]
def txt(h):
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S)
    t=html.unescape(re.sub(r'<[^>]+>',' ',t)); t=re.sub(r'[ \t\r]+',' ',t); return re.sub(r'\n\s*\n+','\n',t)
for f in sys.argv[2:]:
    h=open(os.path.join(d,'c%s.html'%f),encoding='utf-8',errors='ignore').read()
    t=txt(h)
    a=t.find('Karnataka 2023 \n'); 
    s=t[t.find('Home → Karnataka 2023'):]
    head=s[:s.find('Details of PAN')]
    crim=s[s.find('Details of Criminal Cases'):s.find('Disclaimer:')]
    print('=====',f); print(head.strip()); print(crim.strip())
