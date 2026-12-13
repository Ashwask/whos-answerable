import json,re,difflib
from match import norm,load
TYPE={'corp':'Municipal Corporation','mun':'Municipality','np':'Town Panchayat','cb':'Cantonment Board'}
JUNK=r'(?i)\b(uttar|pradesh|road|bazar|branch|civil lines|ltd)\b|,.*$|[^A-Za-z ]'
def clean(s): return re.sub(r'\s+',' ',re.sub(JUNK,' ',s)).strip()
def dsim(a,b): return difflib.SequenceMatcher(None,a[:6],b[:6]).ratio() if a and b else 0
def match_rows(rows,st='UP'):
    L=load(st); out=[None]*len(rows); used=set(); cands=[]
    DT={norm(u.get('dt_name') or '')[:6] for u in L if u.get('dt_name')}
    for i,r in enumerate(rows):
        s=clean(r['district']+' '+r['name']); t=norm(s)
        d0=norm(s.split()[0])[:6] if s.split() else ''
        dknown=max((dsim(d0,x) for x in DT),default=0)>=0.84
        if r['sec']=='cb': t=t.replace('cantt','').replace('cannt','').replace('cant','')
        best=[]
        for u in L:
            c=norm(u['name']).split('cum')[0]
            if r['sec']=='cb': c=c.replace('cantt','').replace('cant','')
            if len(c)<3: continue
            if r['sec']=='cb' and u['type']!=TYPE['cb']: continue
            if r['sec']!='cb' and u['type']==TYPE['cb']: continue
            j=t.rfind(c)
            if j<0: continue
            endgap=len(t)-(j+len(c))
            if endgap>2: continue
            dok=dsim(d0,norm(u.get('dt_name') or ''))>=0.6
            if dknown and not dok and u.get('dt_name'): continue
            best.append((endgap<=2, u['type']==TYPE[r['sec']], dok, len(c), u))
        best.sort(key=lambda x:x[:4],reverse=True)
        if best: cands.append((i,best))
        else:
            # fuzzy on last 1-3 words
            w=s.split(); bestf=(0,None)
            for k in (1,2,3):
                tail=norm(' '.join(w[-k:]))
                if len(tail)<3: continue
                for u in L:
                    if (u['type']==TYPE['cb'])!=(r['sec']=='cb'): continue
                    if dknown and u.get('dt_name') and dsim(d0,norm(u['dt_name']))<0.6: continue
                    sc=difflib.SequenceMatcher(None,tail,norm(u['name'])).ratio()
                    if sc>bestf[0]: bestf=(sc,u)
            if bestf[0]>=0.9 and bestf[1]["name"] not in ("Kalaan","Miranpur Town Panchayat"): cands.append((i,[(True,True,0,0,bestf[1])])); r['_fuzzy']=round(bestf[0],3)
    # assign: strongest first, one-to-one
    order=sorted(cands,key=lambda x:x[1][0][:4],reverse=True)
    for i,best in order:
        for b in best:
            u=b[4]
            if u['cf_ulb_id'] in used: continue
            used.add(u['cf_ulb_id'])
            fz=rows[i].get('_fuzzy')
            out[i]=dict(cf_ulb_id=u['cf_ulb_id'],cf_name=u['name'],ulb=u.get('ulb'),method='fuzzy' if fz else ('contains' if b[1] else 'contains_othertype'),score=fz or 1.0)
            break
    return out
