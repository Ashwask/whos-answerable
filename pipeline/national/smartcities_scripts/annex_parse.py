"""Generic parser for numbered project tables in pdftotext -layout output of Parliament answers."""
import re,sys,json
NUM=re.compile(r'^\s*(\d{1,3})\.?\s{1,}(.*)$')
COST=re.compile(r'^\d{1,3}(,\d{2,3})*(\.\d+)?$|^\d+(\.\d+)?$')
STAT=re.compile(r'(work\s+completed|completed|work\s+in\s+progress[^\s]*(\s*-\s*\d+%)?|in\s+progress|ongoing|under\s+progress|under\s+implementation|tender\w*|dropped|work\s*$)',re.I)
SECT=re.compile(r'^\s*(?:[IVX]+\.?\s*)?(completed|ongoing|on-going|projects? in progress|at implementation stage|under implementation)\b[^\d]{0,60}$',re.I)
def cells(s): return [c for c in re.split(r'\s{2,}',s.strip()) if c]
def parse(path,cities=None,start=None,stop=None,cost_col='first',heads=None,align=None):
    L=open(path,errors='ignore').read().split('\n')
    if start:
        i=next((k for k,l in enumerate(L) if re.search(start,l,re.I)),None)
        L=L[i:] if i is not None else L
    if stop:
        i=next((k for k,l in enumerate(L) if re.search(stop,l,re.I)),None)
        if i: L=L[:i]
    rows=[];gap=[];sect=None;expect=1;hcity=None
    for l in L:
        if not l.strip(): continue
        if heads and not NUM.match(l):
            hm=[h for h in heads if re.fullmatch(r'\s*'+h+r'(\s+Smart\s+City)?\s*',l,re.I)]
            if hm: hcity=hm[0]; gap=[]; continue
        ms=SECT.match(l) if (len(l)-len(l.lstrip()))<8 else None
        if ms and not NUM.match(l):
            sect=ms.group(1); gap=[]; continue
        m=NUM.match(l)
        ok=False
        if m:
            n=int(m.group(1)); c=cells(m.group(2))
            # need a cost-looking cell, and sequence plausibility
            if any(COST.match(x.replace(' ','')) for x in c) and (n==expect or n==expect+1 or n==1 or (rows and n==rows[-1]['n']+1)):
                ok=True
        if not ok:
            if re.search(r'S\.?\s*No|Project\s+Name|Name of|Amount|Rs\.|crore|Cr\)|Annexure|Question|regarding|^\s*\*+\s*$|Total',l,re.I): 
                if re.search(r'Total',l,re.I) and rows: gap=[]
                continue
            gap.append(l.strip()); continue
        city=hcity; c=list(c)
        if cities:
            for cn in cities:
                if c and c[0].lower().startswith(cn.lower()):
                    city=cn; rest=c[0][len(cn):].strip(); c=([rest] if rest else [])+c[1:]; break
        title=[];costs=[];tail=[]
        for x in c:
            xx=x.replace(' ','')
            if COST.match(xx) and not costs and not title and False: pass
            if COST.match(xx): costs.append(float(xx.replace(',',''))); continue
            if costs: tail.append(x)
            else: title.append(x)
        t=' '.join(title)
        rows.append({'n':n,'city':city,'title':t,'costs':costs,'tail':' '.join(tail),'sect':sect,'pre':[], 'post':[]})
        # distribute gap
        if align=='bottom':
            rows[-1]['pre']+=gap
        elif len(rows)>1:
            prev=rows[-2]; cur=rows[-1]
            g=[x for x in gap]
            if not cur['title'] or (cur['title'][:1].islower()):
                k=(len(g)+1)//2 if not prev['title'] or prev['title'][:1].islower() else (1 if len(g)>=1 else 0)
                if not cur['title'] and prev['title'] and not prev['title'][:1].islower(): k=len(g) if len(g)<=2 else (len(g)+1)//2
                prev['post']+=g[:len(g)-k]; cur['pre']+=g[len(g)-k:]
            else: prev['post']+=g
        else:
            rows[-1]['pre']+= gap[-2:] if not rows[-1]['title'] else []
        gap=[]; expect=n+1
    if rows and align!='bottom': rows[-1]['post']+=gap[:3]
    out=[]
    for r in rows:
        post=[];stat_extra=[]
        for p in r['post']:
            pc=cells(p)
            # drop status fragments / cities in continuation
            keep=[x for x in pc if not STAT.fullmatch(x.strip()) and not COST.match(x.replace(' ',''))]
            stat_extra+=[x for x in pc if STAT.fullmatch(x.strip())]
            post.append(' '.join(keep))
        pre=[' '.join(x for x in cells(p) if not STAT.fullmatch(x.strip())) for p in r['pre']]
        title=' '.join([*pre,r['title'],*post]).strip()
        title=re.sub(r'\s+',' ',title)
        out.append({'n':r['n'],'city':r['city'],'title':title,'costs':r['costs'],'tail':(r['tail']+' '+' '.join(stat_extra)).strip(),'sect':r['sect']})
    return out
if __name__=='__main__':
    a=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
    for r in parse(sys.argv[1],**a): print(r)
