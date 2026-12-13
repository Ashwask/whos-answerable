import sys,re,json
from bs4 import BeautifulSoup
s=open(sys.argv[1],encoding='utf-8').read()
i=s.find('Shri-Bhupendra-Patel-CM.jpg'); s=s[s.rfind('<table',0,s.rfind('Chief Minister</span>',0,i)):]
soup=BeautifulSoup(s,'html.parser')
out=[]
for sp in soup.find_all('span',style=re.compile('bold')):
    if True:
        desig=sp.find_previous('h3').get_text(strip=True)
        td=sp.parent
        txt=''
        for n in sp.next_siblings:
            if getattr(n,'name',None) in ('p','a'): break
            if isinstance(n,str): txt+=n
        txt=re.sub(r'\s+',' ',txt).strip().rstrip('.,').strip()
        out.append({'desig':desig,'name':sp.get_text(strip=True),'portfolio':txt})
print(json.dumps(out,ensure_ascii=False,indent=0))
