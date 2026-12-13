import json,time,urllib.request,urllib.parse,sys
UA='whos-answerable-civic/0.1 (transparency research)'
out=[]
for ls in (18,17):
  for kw in ('smart city','smart cities'):
    p=1
    while True:
        u='https://sansad.in/api_ls/question/qetFilteredQuestionsAns?'+urllib.parse.urlencode({'loksabhaNo':ls,'pageNo':p,'locale':'en','pageSize':100,'keyWord':kw})
        for a in range(4):
            try: d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=90));break
            except Exception as e: print(e,file=sys.stderr);time.sleep(5*(a+1))
        L=d[0]['listOfQuestions']; tot=d[0]['totalRecordSize']
        for q in L: q['_ls']=ls; out.append(q)
        print(ls,kw,p,tot,len(L),file=sys.stderr)
        time.sleep(1.2)
        if p*100>=tot or not L: break
        p+=1
seen=set();res=[]
for q in out:
    k=(q['_ls'],q['quesNo'],q['date'],q['type'])
    if k in seen: continue
    seen.add(k);res.append({k2:q[k2] for k2 in ('_ls','quesNo','type','date','subjects','ministry','questionsFilePath')})
json.dump(res,open(sys.argv[1],'w'),indent=0)
print(len(res))
