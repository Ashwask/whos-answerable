import json, time, urllib.request, os, sys
UA="whos-answerable-civic/0.1 (transparency research)"
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
for ls in (18,17):
    p=1
    while True:
        fn=f"{out}/ls{ls}_p{p}.json"
        if not os.path.exists(fn):
            url=f"https://sansad.in/api_ls/question/qetFilteredQuestionsAns?loksabhaNo={ls}&pageNo={p}&locale=en&pageSize=3000"
            for a in range(3):
                try:
                    r=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":UA}),timeout=300).read(); break
                except Exception as e:
                    print("err",e,flush=True); time.sleep(10)
            open(fn,"wb").write(r); time.sleep(1.5)
        d=json.load(open(fn)); n=len(d[0]['listOfQuestions'])
        print(ls,p,n,flush=True)
        if n<3000: break
        p+=1
