import json,re,sys
d=json.load(open(sys.argv[1]))
def c(s): 
    s=re.sub(r'</?br\s*/?>',' | ',s or ''); s=re.sub(r'<[^>]+>','',s); return re.sub(r'\s+',' ',s).strip(' |')
out=[]
for r in d:
    od=c(r['OfficerDetails']).split(' | ')
    name=od[1] if len(od)>1 else od[0]
    batch=od[2] if len(od)>2 else ''
    out.append({'name':name,'batch':re.sub(r'\s+',' ',batch),'post':c(r['PostDetails']),'ca':c(r['CAPostDetails'])})
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
for o in out: print(o['name'],'|',o['batch'],'|',o['post'][:160],'|| CA:',o['ca'][:300])
