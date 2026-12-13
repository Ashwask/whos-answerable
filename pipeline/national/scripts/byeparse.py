import pandas as pd, re, sys, json, glob, os
def cells(f):
    x=pd.read_excel(f,header=None)
    rows=[]
    for r in x.itertuples(index=False):
        v=[c for c in r if str(c)!='nan']
        rows.append(v)
    return rows
def num(c):
    try: return float(str(c).replace(',',''))
    except: return None
def parse(f):
    rows=cells(f)
    txt='\n'.join(' | '.join(map(str,r)) for r in rows)
    m=re.search(r'(Assembly|Parliamentary)\s+Constituency\s+of\s+([^,\n|]+)',txt,re.I)
    kind='AC' if m and m.group(1).lower().startswith('a') else ('PC' if m else None)
    state=m.group(2).strip() if m else None
    m2=re.search(r'No\.?\s*and\s*Name\s*of\s*(?:Assembly|Parliamentary)\s*Constitu\w*\s*\|?\s*(\d+)\s*(?:\(([A-Z]+)\))?\s*-?\s*([^\n|]+)',txt,re.I)
    no=int(m2.group(1)) if m2 else None
    name=m2.group(3).strip() if m2 else None
    dd=re.search(r'Date Of Declaration Of result\s*\|\s*([0-9./-]+)',txt,re.I)
    decl=dd.group(1) if dd else None
    reason=re.search(r'reason thereof\s*\|\s*([^\n]+)',txt,re.I)
    # candidates
    start=None
    for i,r in enumerate(rows):
        if r and any('VOTES POLLED BY EACH CANDIDATE' in str(c).upper() for c in r): start=i
    cands=[]
    if start is not None:
        for r in rows[start+1:]:
            if not r: continue
            if str(r[0]).upper().startswith('TOTAL'): break
            if num(r[0]) is not None and len(r)>=6 and float(num(r[0])).is_integer():
                nums=[num(c) for c in r]
                tot=nums[-1]
                # party: full name column = index 5 in standard layout, find text col after category
                cands.append({'name':str(r[1]).strip(),'party':str(r[5]).strip() if len(r)>7 else '', 'votes':tot,'row':[str(c) for c in r]})
    win=max(cands,key=lambda c:c['votes'] or 0) if cands else None
    return dict(file=f,kind=kind,state=state,no=no,cname=name,decl=decl,reason=reason.group(1).strip() if reason else None,winner=win['name'] if win else None,party=win['party'] if win else None,ncand=len(cands),row=win['row'] if win else None)
if __name__=='__main__':
    out=[]
    for f in sys.argv[2:]:
        try: out.append(parse(f))
        except Exception as e: out.append(dict(file=f,error=str(e)))
    json.dump(out,open(sys.argv[1],'w'),indent=1,ensure_ascii=False)
    for o in out: print(o.get('kind'),o.get('state'),o.get('no'),o.get('cname'),'|',o.get('winner'),'|',o.get('party'),'|',o.get('decl'),o.get('ncand'),o.get('error',''))
