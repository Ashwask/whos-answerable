"""NHAI MIS lists (Under Implementation 01-Nov-2026; Awarded but not started 01-Oct-2026) -> contracts_nhai.json."""
import pdfplumber, json, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from common import LGD, NAME, st_abbr, scrub, norm_contractor
import nhai_parse2
R = os.path.join(os.path.dirname(__file__), '../money2/raw/nhai')
BASE = 'https://nhai.gov.in/nhai/sites/default/files/mix_file/'
def iso(d):
    m = re.match(r'(\d{1,2})[-./](\d{1,2})[-./](\d{2,4})$', d or '')
    if not m: return None
    y = m.group(3); y = ('20' + y) if len(y) == 2 else y
    return f'{y}-{int(m.group(2)):02d}-{int(m.group(1)):02d}'
def num(s):
    try: return float(str(s).replace(',', ''))
    except Exception: return None
def states(s):
    s = re.sub(r'\s+', ' ', s or '').strip()
    parts = [p.strip() for p in re.split(r',| and (?=[A-Z])', s) if p.strip()]
    ab = [st_abbr(p) for p in parts]
    if not any(ab):  # repeated names like "Bihar Bihar"
        for k, v in NAME.items():
            if v.lower() in s.lower(): ab = [k]; break
    return [a for a in ab if a]
rows = []
# Under implementation
uc = []
with pdfplumber.open(f'{R}/UNDER_CONSTRUCTION_MIS-OCT2026.pdf') as pdf:
    for i, pg in enumerate(pdf.pages):
        for r in nhai_parse2.records(pg): r['page'] = i + 1; uc.append(r)
prev = 0
for k, r in enumerate(uc):
    nxt = uc[k + 1]['sr'] if k + 1 < len(uc) else None
    if r['sr'] != prev + 1 and (nxt == prev + 2 or nxt is None):
        if r['sr'] is not None and r['sr'] < prev: r['project'] = f"{r['sr']} {r['project']}"
        r['sr'] = prev + 1
    prev = r['sr'] or prev
for r in uc:
    ab = states(r['state']); d = r['dates']
    loa, appt = (iso(d[0]), iso(d[1])) if len(d) >= 2 else (None, iso(d[0]) if d else None)
    c = scrub(r['concessionaire']) or None
    cost = num(r['cost_cr'])
    rows.append({'st': LGD.get(ab[0]) if ab else None, 'st_abbr': ab[0] if ab else None, 'st_name': re.sub(r'\s+', ' ', r['state']).strip(), 'states': ab,
                 'dept': 'National Highways Authority of India (MoRTH)', 'title': re.sub(r'\s+', ' ', r['project']).strip(), 'nh': r['nh'], 'length_km': num(r['length_km']),
                 'value_rs': round(cost * 1e7) if cost is not None else None, 'contractor': norm_contractor(c), 'contractor_raw': c,
                 'awarded': loa, 'appointed': appt, 'mode': r['mode'] or None, 'lanes': r['lanes'] or None, 'list': 'Under Implementation, status as on 2026-11-01', 'sr': r['sr'],
                 'status': 'official', 'source': BASE + 'UNDER_CONSTRUCTION_MIS-OCT2026.pdf', 'as_of': '2026-11-01'})
n_uc = len(rows)
# Awarded but not started (ruled table)
with pdfplumber.open(f'{R}/Awarded_Not_appointed_mis_October_2026.pdf') as pdf:
    for pg in pdf.pages:
        for t in pg.extract_tables():
            for row in t:
                row = [(c or '').replace('\n', ' ').strip() for c in row]
                if len(row) < 10 or not re.match(r'^\d+$', row[0]): continue
                sr, proj, nh, ln, loa, cost, mode, lanes, conc, st = row[:10]
                ab = states(st); c = scrub(conc) or None; cv = num(cost)
                rows.append({'st': LGD.get(ab[0]) if ab else None, 'st_abbr': ab[0] if ab else None, 'st_name': st, 'states': ab,
                             'dept': 'National Highways Authority of India (MoRTH)', 'title': re.sub(r'\s+', ' ', proj), 'nh': nh, 'length_km': num(ln),
                             'value_rs': round(cv * 1e7) if cv is not None else None, 'contractor': norm_contractor(c), 'contractor_raw': c,
                             'awarded': iso(re.sub(r'\s+', '', loa)), 'appointed': None, 'mode': mode or None, 'lanes': lanes or None, 'list': 'Awarded but not started, status as on 2026-10-01', 'sr': int(sr),
                             'status': 'official', 'source': BASE + 'Awarded_Not_appointed_mis_October_2026.pdf', 'as_of': '2026-10-01'})
meta = {'source': [BASE + 'UNDER_CONSTRUCTION_MIS-OCT2026.pdf', BASE + 'Awarded_Not_appointed_mis_October_2026.pdf'], 'publisher': 'NHAI monthly MIS (nhai.gov.in)', 'as_of': '2026-12-12',
        'n_under_implementation': n_uc, 'n_awarded_not_started': len(rows) - n_uc,
        'note': 'Parsed from PDF tables by word position; value_rs = Total Awarded Cost (Rs crore) x 1e7; awarded = LOA date (civil work); appointed = appointed/start date. contractor = Concessionaire column (EPC contractor or HAM/BOT/TOT concessionaire SPV). Multi-state projects: st = first state listed, all in states. No district in source.'}
json.dump({'meta': meta, 'rows': rows}, open(os.path.join(os.path.dirname(__file__), '../money2/contracts_nhai.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print(meta['n_under_implementation'], meta['n_awarded_not_started'])
print('no contractor', sum(1 for r in rows if not r['contractor']), 'no st', sum(1 for r in rows if not r['st']), 'no value', sum(1 for r in rows if r['value_rs'] is None), 'no award', sum(1 for r in rows if not r['awarded']))
print('total Rs cr', round(sum(r['value_rs'] or 0 for r in rows) / 1e7))
