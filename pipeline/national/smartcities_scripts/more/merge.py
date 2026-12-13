#!/usr/bin/env python3
"""Merge more/cities/<slug>.json into more/projects_more.json and print a coverage table (markdown)."""
import json, os, re, sys
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'smartcities', 'more')
T = json.load(open(os.path.join(B, 'targets.json')))
DASH = re.compile('[‒–—―]')
def clean(o):
    if isinstance(o, str): return DASH.sub('-', o)
    if isinstance(o, list): return [clean(x) for x in o]
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    return o
out, rows = {}, []
for city, t in T.items():
    p = os.path.join(B, 'cities', t['slug'] + '.json')
    if not os.path.exists(p):
        d = {'projects': [], 'source_urls': [], 'tried_not_found': 'not processed'}
    else:
        d = clean(json.load(open(p)))
    pr = d.get('projects', [])
    def toint(v):
        try: return int(v) if v is not None else None
        except Exception: return None
    for r in pr: r['cost_rs'] = toint(r.get('cost_rs'))
    impl = [r for r in pr if r.get('source_type') != 'scp']
    cost = sum(r['cost_rs'] for r in pr if r['cost_rs'])
    icost = sum(r['cost_rs'] for r in impl if r['cost_rs'])
    rec = {k: v for k, v in (d.get('reconciled', {}) or {}).items() if k in ('gap_note',)}
    tt = t['totals']
    scp = [r for r in pr if r.get('source_type') == 'scp']
    rec.update({'rows': len(pr), 'rows_implemented_or_reported': len(impl), 'cost_rs': icost, 'cost_note': 'cost_rs sums non-SCP rows only (SCP proposals excluded); scp_cost_rs is the proposal total', 'scp_rows': len(scp), 'scp_cost_rs': sum(r['cost_rs'] for r in scp if r['cost_rs']),
                'official_total_projects': tt['projects'], 'official_total_cost_rs': tt['cost_rs'],
                'official_as_of': tt['as_of'], 'official_source': tt['source']})
    rec.setdefault('gap_note', '')
    out[city] = {'state_abbr': t['st'], 'spv': t['spv'], 'projects': pr, 'reconciled': rec,
                 'source_urls': d.get('source_urls', []), 'tried_not_found': d.get('tried_not_found', '')}
    n = lambda k: sum(1 for r in pr if r.get(k))
    ev = sum(1 for r in pr if r.get('evidence') == 'official')
    ni = lambda k: sum(1 for r in impl if r.get(k))
    rows.append([city, t['st'], len(pr), len(impl), ev, ni('cost_rs'), ni('contractor'), tt['projects'],
                 round(icost / 1e7, 2), len(scp), round(rec['scp_cost_rs'] / 1e7, 2), round(tt['cost_rs'] / 1e7, 2) if tt['cost_rs'] else None,
                 (f"{round(100*len(impl)/tt['projects'])}%" if tt['projects'] else ''),
                 ', '.join(sorted({r.get('source_type','') for r in pr if r.get('source_type')}))])
json.dump(out, open(os.path.join(B, 'projects_more.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('| city | ST | rows | non-SCP rows | official-evidence rows | non-SCP with cost | non-SCP with contractor | official total projects | non-SCP cost Rs cr | SCP rows | SCP cost Rs cr | official cost Rs cr | non-SCP rows/official | source types |')
print('|' + '---|' * 14)
for r in rows: print('| ' + ' | '.join('' if x is None else str(x) for x in r) + ' |')
tot = sum(r[2] for r in rows); print(f'\nTOTAL rows {tot}; cities with >=1 row {sum(1 for r in rows if r[2])}', file=sys.stderr)
