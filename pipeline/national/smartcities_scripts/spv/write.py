import json,sys,os
OUT='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/spv'
def P(title,source,sector=None,cost=None,status=None,agency=None,contractor=None,start=None,completion=None,as_of='2026-12-13'):
    return dict(title=title,sector=sector,cost_rs=cost,status=status,agency=agency,contractor=contractor,start=start,completion=completion,source=source,as_of=as_of)
def W(city,slug,st,spv,url,projects,srcs,note):
    d=dict(city=city,slug=slug,st_abbr=st,spv=spv,spv_url=url,projects=projects,source_urls=srcs,note=note)
    s=json.dumps(d,ensure_ascii=False,indent=1)
    assert '—' not in s and '–' not in s
    open(os.path.join(OUT,slug+'.json'),'w').write(s); print(slug,len(projects))
def cr(x): return round(float(x)*1e7)
