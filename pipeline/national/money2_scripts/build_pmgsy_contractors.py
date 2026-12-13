"""Join India Data Portal (ISB) PMGSY roads file (ODC-BY, extracted from OMMAS, retrieval 2021-04-01) to money/contracts_pmgsy.json on package id + sanction year."""
import csv, json, collections, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import scrub, norm_contractor
H = os.path.join(os.path.dirname(__file__), '..')
SRC = "https://ckandev.indiadataportal.com/dataset/pradhan-mantri-gram-sadak-yojana-pmgsy (resource 14c4a773-61bb-4cc3-9ba5-fc21e16fe8d7, ODC-BY 1.0, source OMMAS / MoRD, data_retreival_date 2021-04-01)"
ny = lambda s: re.sub(r'\s', '', s or '')
bad = {'', 'NONE', 'NA', 'NAN', 'NULL', '-', '0'}
idx = collections.defaultdict(lambda: collections.defaultdict(lambda: {'works': 0, 'raw': set(), 'person': set()}))
for r in csv.DictReader(open(f'{H}/money2/raw/idp/pmgsy_idp.csv', encoding='utf-8', errors='replace')):
    p = (r['packages'] or '').strip().upper()
    if p in bad: continue
    firm = scrub(r['company_name']); person = scrub(r['contractor_name'])
    name = firm if (firm or '').upper() not in bad else person
    if not name or name.upper() in bad: continue
    k = norm_contractor(name)
    e = idx[(p, ny(r['sanctioned_year']))][k]; e['works'] += 1; e['raw'].add(name)
    if person and person.upper() not in bad and person != name: e['person'].add(person)
d = json.load(open(f'{H}/money/contracts_pmgsy.json'))['rows']
P = collections.defaultdict(lambda: {'years': set(), 'st': None, 'st_name': None, 'n': 0})
for r in d:
    x = P[r['package'].strip().upper()]; x['years'].add(ny(r['sanction_year'])); x['st'] = r['st']; x['st_name'] = r['st_name']; x['n'] += 1
out = {}; cov = collections.defaultdict(lambda: {'packages': 0, 'with_contractor': 0, 'works': 0, 'works_with_contractor': 0})
for p, x in P.items():
    c = cov[x['st_name']]; c['packages'] += 1; c['works'] += x['n']
    cons = []
    for y in sorted(x['years']):
        for k, e in idx.get((p, y), {}).items():
            cons.append({'contractor': k, 'contractor_raw': sorted(e['raw'])[0], 'sanction_year': y, 'works': e['works']})
    if cons:
        c['with_contractor'] += 1; c['works_with_contractor'] += x['n']
        out[p] = {'st': x['st'], 'st_name': x['st_name'], 'contractors': cons, 'status': 'official', 'source': SRC, 'as_of': '2021-04-01'}
for s, c in cov.items(): c['pct_packages'] = round(100 * c['with_contractor'] / c['packages'], 1)
tot = {k: sum(c[k] for c in cov.values()) for k in ('packages', 'with_contractor', 'works', 'works_with_contractor')}
meta = {'source': SRC, 'join': 'package id + sanction year against ../money/contracts_pmgsy.json', 'as_of': '2026-12-12', 'data_as_of': '2021-04-01',
        'note': 'contractor = company_name as published (falls back to contractor_name), normalised; contractor_raw as published. Works sanctioned after about 2020-21 are not in the source file.',
        'totals': tot, 'coverage_by_state': dict(sorted(cov.items()))}
json.dump({'meta': meta, 'packages': out}, open(f'{H}/money2/pmgsy_contractors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print(tot); print(len(out))
