import re, os, sys, time, urllib.request, json
sys.path.insert(0, sys.argv[1]); from common import *
F=sys.argv[2]; UA="whos-answerable-civic/0.1 (transparency research)"
t=open(F+'/raw/prs_states.html').read()
links=sorted(set(re.findall(r'href="(/budgets/states/[a-z\-]+-budget-analysis-(?:2026-27|2025-26))"',t)))
last=[0]
def get(u,fn):
    if os.path.exists(fn) and os.path.getsize(fn)>1000: return open(fn,'rb').read()
    w=10.5-(time.time()-last[0])
    if w>0: time.sleep(w)
    last[0]=time.time()
    d=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=120).read()
    open(fn,'wb').write(d); return d
man=[]
links.sort(key=lambda x: (0 if '2026-27' in x else 1, x))
for l in links:
    m=re.match(r'/budgets/states/(.+)-budget-analysis-(\d{4}-\d{2})',l); name,fy=m.group(1),m.group(2)
    a=abbr(name.replace('-',' '))
    if not a: print("noabbr",name); continue
    try:
        h=get("https://prsindia.org"+l, F+f'/raw/prs/{a}_{fy}.html').decode('utf8','replace')
    except Exception as e:
        print("err",l,e,flush=True); continue
    pdfs=[p for p in re.findall(r'href="([^"]+\.pdf)"',h) if 'budget_state' in p]
    rec={"st":a,"fy":fy,"page":"https://prsindia.org"+l}
    if pdfs and fy=='2026-27':
        pu=pdfs[0] if pdfs[0].startswith('http') else "https://prsindia.org"+pdfs[0]
        os.makedirs(F+f'/docs/{a}',exist_ok=True); fn=F+f'/docs/{a}/prs_'+os.path.basename(pu)
        try:
            get(pu,fn); rec.update(pdf=pu,file=os.path.relpath(fn,F),sha256=sha256(fn))
        except Exception as e: print("pdferr",pu,e)
    man.append(rec); print(a,fy,bool(pdfs),flush=True)
    json.dump(man,open(F+'/raw/prs_manifest.json','w'),indent=0)
print("DONE")
