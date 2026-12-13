import json,glob,re,os,time,urllib.request,sys
F=sys.argv[1]; UA="whos-answerable-civic/0.1 (transparency research)"
qs=[]
for f in sorted(glob.glob(F+'/raw/sansad/ls*_p*.json')):
    qs+=json.load(open(f))[0]['listOfQuestions']
pat=re.compile(r'finance commission|XV ?FC|15th FC|FC-XV|local bodies|panchayat.*(grant|fund)|grants? to (rural|urban|local)|health grant|16th finance|sixteenth|(grant|fund).*panchayat',re.I)
hits=[q for q in qs if pat.search(q['subjects'] or '') and not re.search(r'reservation|vending|PMAY|eBus|differently',q['subjects'],re.I)]
os.makedirs(F+'/docs/IN/sansad',exist_ok=True)
man=[]
for q in hits:
    u=q['questionsFilePath']; 
    if not u: continue
    fn=F+f"/docs/IN/sansad/LS{q['lokNo']}_{q['type'][0]}{q['quesNo']}_{q['date'].replace('.','')}.pdf"
    if not os.path.exists(fn):
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=120).read(); open(fn,'wb').write(d)
        except Exception as e: print('err',u,e); continue
        time.sleep(1.1)
    man.append({"house":"LS","lok":q['lokNo'],"no":q['quesNo'],"type":q['type'],"date":q['date'],"ministry":q['ministry'],"subject":q['subjects'].strip(),"members":q['member'],"url":u,"file":os.path.relpath(fn,F)})
json.dump(man,open(F+'/raw/sansad_manifest.json','w'),indent=0); print(len(man))
