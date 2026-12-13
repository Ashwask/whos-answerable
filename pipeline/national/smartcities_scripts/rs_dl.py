import json,time,urllib.request,os,sys,subprocess
UA='whos-answerable-civic/0.1 (transparency research)'
d=json.load(open(sys.argv[1])); od=sys.argv[2]; os.makedirs(od,exist_ok=True)
for q in d:
    if 'HOUSING' not in str(q.get('min_name','')).upper(): continue
    if int(q['ses_no'])<259 or not q.get('files'): continue
    fn=os.path.join(od,'rs%s_%s_%d_%s.pdf'%(q['ses_no'],q['qtype'].strip()[0],int(q['qno']),q['adate'][:10]))
    if os.path.exists(fn): continue
    for a in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(q['files'],headers={'User-Agent':UA}),timeout=90).read(); open(fn,'wb').write(b); break
        except Exception as e: print('err',q['files'],e,file=sys.stderr); time.sleep(5*(a+1))
    time.sleep(1.2)
    if os.path.exists(fn): subprocess.run(['pdftotext','-layout',fn,fn[:-4]+'.txt'])
