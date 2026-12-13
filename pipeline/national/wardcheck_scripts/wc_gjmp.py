import json, re, sys, os
ROOT='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad'
def norm(s):
    s=(s or '').lower().replace('ward','')
    return re.sub(r'[^a-z0-9ऀ-ॿ]','',s)
def ours(slug):
    return json.load(open(f'{ROOT}/app/data/city/{slug}/wards.json'))['wards']
def write(slug, city, source, official_count, same, note, official, mapping=None, extra=None):
    """official: {no(str): name}; mapping: our_id->official_no (default identity)"""
    W=ours(slug); wards={}; diffs=[]
    for w in W:
        oid=w['id']; no=(mapping or {}).get(oid, oid if mapping is None else None)
        if no is None or str(no) not in official:
            wards[oid]={'official_no':None,'official_name':None,'match':'unknown' if not official else 'not_in_official','our_name':w['name']}
            continue
        nm=official[str(no)]
        if nm is None:
            wards[oid]={'official_no':int(no) if str(no).isdigit() else no,'official_name':None,'match':'same' if str(no)==oid and same else 'unknown','our_name':w['name']}
            continue
        m='same' if str(no)==oid else 'renumbered'
        wards[oid]={'official_no':int(no) if str(no).isdigit() else no,'official_name':nm,'match':m,'our_name':w['name']}
        if norm(nm)!=norm(w['name']):
            diffs.append({'our_id':oid,'our_name':w['name'],'official_no':wards[oid]['official_no'],'official_name':nm})
    out={'city':city,'official_source':source,'official_count':official_count,'our_count':len(W),
         'same_delimitation':same,'scheme_note':note,'wards':wards,'name_diffs':diffs}
    if extra: out.update(extra)
    s=json.dumps(out,ensure_ascii=False,indent=1)
    assert '—' not in s and '–' not in s, 'dash'
    open(f'{ROOT}/national/wardcheck/{slug}.json','w').write(s)
    print(slug,'wards',len(wards),'diffs',len(diffs))
