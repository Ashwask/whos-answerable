import json,time,urllib.request,os,sys,subprocess
UA='whos-answerable-civic/0.1 (transparency research)'
d=json.load(open(sys.argv[1])); od=sys.argv[2]; os.makedirs(od,exist_ok=True)
for q in d:
    if 'HOUSING' not in q['ministry']: continue
    y=int(q['date'][-4:])
    if y<2023: continue
    fn=os.path.join(od,'ls%s_%s_%s_%s.pdf'%(q['_ls'],q['type'][0],q['quesNo'],q['date'].replace('.','')))
    if os.path.exists(fn): continue
    u=q['questionsFilePath']
    for a in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=90).read(); open(fn,'wb').write(b); break
        except Exception as e: print('err',u,e,file=sys.stderr); time.sleep(5*(a+1))
    time.sleep(1.2)
    if os.path.exists(fn): subprocess.run(['pdftotext','-layout',fn,fn[:-4]+'.txt'])
