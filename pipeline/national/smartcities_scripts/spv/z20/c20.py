import json,re,os
OUT="/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/spv"
FETCH="2026-12-13"
def clean(s):
    if s is None: return None
    s=str(s).replace('—',', ').replace('–',' to ')
    s=re.sub(r'\s+',' ',s).strip()
    return s or None
def cr(v):
    if v is None: return None
    m=re.search(r'([\d,]+(?:\.\d+)?)\s*(cr|crore|lakh|lac)',str(v),re.I)
    if not m: return None
    n=float(m.group(1).replace(',',''))
    mult=10**7 if m.group(2).lower().startswith('cr') else 10**5
    return round(n*mult)
def proj(title,source,sector=None,cost=None,status=None,agency=None,contractor=None,start=None,completion=None,as_of=FETCH):
    return dict(title=clean(title),sector=clean(sector),cost_rs=cost,status=clean(status),agency=clean(agency),contractor=clean(contractor),start=clean(start),completion=clean(completion),source=source,as_of=as_of)
def write(city,slug,st,spv,spv_url,projects,sources,note):
    d=dict(city=city,slug=slug,st_abbr=st,spv=spv,spv_url=spv_url,projects=projects,source_urls=sources,note=clean(note))
    s=json.dumps(d,ensure_ascii=False,indent=1)
    assert '–' not in s and '—' not in s
    open(os.path.join(OUT,slug+'.json'),'w').write(s)
    print(slug,len(projects))
