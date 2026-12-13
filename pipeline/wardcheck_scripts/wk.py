import re,html,sys,json
def clean(s):
    s=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',s); s=re.sub(r'\{\{[^}]*\}\}','',s); s=re.sub(r"'''?|<[^>]+>",'',s)
    return s.strip()
def parse(path):
    t=html.unescape(open(path).read()); out={}
    for line in t.split('\n'):
        if not line.startswith('|') or '||' not in line: continue
        cells=[clean(c) for c in re.split(r'\|\|',line.lstrip('|'))]
        cells=[re.sub(r'^.*?\|\s*','',c) if c.startswith(('rowspan','style','colspan')) else c for c in cells]
        for k,c in enumerate(cells[:-1]):
            if re.fullmatch(r'\d{1,3}',c):
                nm=cells[k+1]
                if nm and not re.fullmatch(r'\d+',nm): out.setdefault(int(c),nm); break
    return out
def norm(s):
    s=s.lower(); s=re.sub(r'\b(ward|nagar|no\.?|word|shri|sri|dr\.?|shaheed|the)\b','',s); return re.sub(r'[^a-z]','',s)
def compare(slug,off):
    sys.path.insert(0,'.'); from w import ours
    d=ours(slug); res={}; diffs=[]
    import difflib
    for x in d['wards']:
        i=int(x['id']); o=off.get(i)
        if o is None: res[x['id']]={'official_no':None,'official_name':None,'match':'unknown'}; continue
        r=difflib.SequenceMatcher(None,norm(x['name']),norm(o)).ratio()
        ok = r>=0.6 or (norm(x['name']) and (norm(x['name']) in norm(o) or norm(o) in norm(x['name'])))
        if ok:
            res[x['id']]={'official_no':str(i),'official_name':o,'match':'same','our_name':x['name']}; continue
        best=max(off.items(),key=lambda kv:difflib.SequenceMatcher(None,norm(x['name']),norm(kv[1])).ratio())
        br=difflib.SequenceMatcher(None,norm(x['name']),norm(best[1])).ratio()
        if br>=0.75:
            res[x['id']]={'official_no':str(best[0]),'official_name':best[1],'match':'renumbered','our_name':x['name'],'official_name_at_our_no':o}
        else:
            res[x['id']]={'official_no':str(i),'official_name':o,'match':'unknown','our_name':x['name'],'note':'name differs at this number; no confident match elsewhere'}
        diffs.append({'id':x['id'],'ours':x['name'],'official_at_same_no':o,'resolved':res[x['id']]['match'],'official_no':res[x['id']]['official_no']})
    return res,diffs
