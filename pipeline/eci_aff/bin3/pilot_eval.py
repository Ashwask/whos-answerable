# Compare all3/results_pilot.json with the hand-verified pilot values in pilot.json.
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
P = {r['name']: r for r in json.load(open(os.path.join(R, 'pilot.json')))['results']}
M = {'mla_162_0': 'Rizwan Arshad', 'mla_164_0': 'Dinesh Gundu Rao', 'mla_169_0': 'Uday B. Garudachar', 'mla_075_0': 'Santosh S. Lad', 'mla_093_0': 'B. Nagendra', 'mp_25_0': 'P. C. Mohan'}
res = json.load(open(os.path.join(R, 'all3', 'results_pilot.json')))['results']
tot = {'read': 0, 'correct': 0, 'high': 0, 'high_correct': 0, 'checkable': 0}
for r in res:
    nm = M[os.path.basename(r['pdf_file'])[:-4]]; p = P[nm]
    for k in ('pending', 'framed', 'convictions', 'assets_rs', 'liabilities_rs'):
        truth = p[k]
        if truth is None: continue
        tot['checkable'] += 1
        v = r[k]; c = r['field_confidence'].get(k)
        ok = v is not None and abs(v - truth) <= (5 if k.endswith('_rs') else 0)
        tot['read'] += v is not None; tot['correct'] += ok
        if c == 'high': tot['high'] += 1; tot['high_correct'] += ok
        print('%-20s %-15s truth=%-12s got=%-12s conf=%-6s %s' % (nm, k, truth, v, c, 'OK' if ok else ('--' if v is None else 'WRONG')))
print(tot)
