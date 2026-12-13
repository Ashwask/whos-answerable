import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract3 import read_doc, resolve_row
for b in sys.argv[1:]:
    d = read_doc(b)
    print('=====', b, d['lang'], 'pb', d['pb_page'], 'hits', d.get('hitsB'))
    for k, f in d['fields'].items(): print(' ', k, f['page'], f['reads'], '| label:', f['label'][:60])
    for k, r in d.get('rows', {}).items():
        v, srcs, ev = resolve_row(r)
        print(' ', k, r['page'], v, srcs, {s: (round(sum(x[0])), x[1][:6]) for s, x in r['reads'].items()}, '| label:', r['label'][:50])
