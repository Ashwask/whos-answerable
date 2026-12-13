import json,sys,os
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad'
def ours(slug):
    return json.load(open(f'{B}/app/data/city/{slug}/wards.json'))
def write(slug,obj):
    s=json.dumps(obj,ensure_ascii=False,indent=1).replace('\u2014',', ').replace('\u2013','-')
    assert '—' not in s and '–' not in s, 'dash'
    open(f'{B}/national/wardcheck/{slug}.json','w').write(s)
    print('wrote',slug,len(obj.get('wards',{})))
