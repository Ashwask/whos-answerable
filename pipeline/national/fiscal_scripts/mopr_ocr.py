import json, os, sys, time, urllib.request, subprocess, re
sys.path.insert(0, sys.argv[1]); from common import *
F=sys.argv[2]
UA="whos-answerable-civic/0.1 (transparency research)"
import fitz
rows=json.load(open(F+'/raw/mopr_release_list.json'))
os.makedirs(F+'/raw/mopr_ro_txt',exist_ok=True)
man=[]
for r in rows:
    u=r['pdf']
    if not u: continue
    t=r['title'].replace('–','-')
    m=re.search(r'Grant\s*-?\s*(.*?)\s*-?\s*FY',t)
    names=re.split(r',| and | & ',m.group(1)) if m else []
    sts=[abbr(x.strip(' -')) for x in names if x.strip(' -')]
    sts=[s for s in sts if s] or ["IN"]
    d=F+f'/docs/{sts[0]}'; os.makedirs(d,exist_ok=True)
    fn=d+'/mopr_release_'+os.path.basename(u)
    if not os.path.exists(fn):
        data=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=120).read()
        open(fn,'wb').write(data); time.sleep(1.1)
    tx=F+'/raw/mopr_ro_txt/'+os.path.basename(u)+'.txt'
    if not os.path.exists(tx):
        doc=fitz.open(fn); out=[]
        for i,p in enumerate(doc):
            if i>=3: break
            png=F+'/raw/mopr_ro_txt/_tmp.png'; p.get_pixmap(dpi=250).save(png)
            out.append(subprocess.run(['tesseract',png,'-','--psm','6'],capture_output=True,text=True).stdout)
        open(tx,'w').write('\n=====PAGE=====\n'.join(out))
    man.append({**r,"title":t,"states":sts,"file":os.path.relpath(fn,F),"sha256":sha256(fn),"ocr":os.path.relpath(tx,F)})
    print(len(man),t[:70],flush=True)
json.dump(man,open(F+'/raw/mopr_ro_manifest.json','w'),indent=0)
print("DONE")
