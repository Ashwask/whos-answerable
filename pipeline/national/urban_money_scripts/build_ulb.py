"""Build urban_money/ulb_<ST>.json from CityFinance public API raw files."""
import json, os, glob, re, sys, collections
H = os.path.dirname(os.path.abspath(__file__)); N = os.path.dirname(H)
sys.path.insert(0, os.path.join(N, 'money_scripts'))
from common import LGD, NAME
R = f'{N}/urban_money/raw/cf'; OUT = f'{N}/urban_money'
AS_OF = '2026-12-12'
CF2ECI = {'LDK': 'LA', 'DN': 'DN'}
YEARS = ["2015-16","2016-17","2017-18","2018-19","2019-20","2020-21","2021-22","2022-23","2023-24","2024-25","2025-26"]
allu = json.load(open(f'{R}/all_ulbs.json'))['data']
def num(v):
    if v in (None, '', 'N/A', 'NA', '-'): return None
    try: return float(v)
    except Exception: return None
# 1) bs-is standardized income statements
CODEKEY = {110: 'tax_revenue', 120: 'assigned_revenue', 130: 'rental_income', 140: 'fee_user_charges', 150: 'sale_hire_charges', 160: 'revenue_grants',
           170: 'income_from_investment', 171: 'interest_earned', 180: 'other_income', 100: 'other_income_misc', 210: 'establishment_exp', 220: 'administrative_exp',
           230: 'operation_maintenance_exp', 240: 'interest_finance_exp', 250: 'programme_exp', 260: 'revenue_grants_exp', 270: 'provisions_write_off', 271: 'misc_exp', 272: 'depreciation', 200: 'other_exp', 280: 'prior_period_items'}
bs = collections.defaultdict(lambda: collections.defaultdict(dict))  # id -> fy -> field
for f in glob.glob(f'{R}/bsis/*.json'):
    for r in json.load(open(f))['resp'].get('data', []):
        li = r.get('lineItem') or ''
        key = CODEKEY.get(r.get('code')) if isinstance(r.get('code'), int) else None
        if r.get('key') == 'totalIncome': key = 'total_income'
        elif li.startswith('Total Expenditure'): key = 'total_expenditure'
        elif li.startswith('Net Surplus'): key = 'net_surplus'
        if not key: continue
        for k, v in r.items():
            m = re.match(r'^(\d{4})(\d{2})_([0-9a-f]{24})$', k)
            if m and isinstance(v, (int, float)):
                fy = f'{m.group(1)}-{m.group(2)}'; bs[m.group(3)][fy][key] = v
# 2) compare tool (ledger, newest years)
KN = {'Total Revenue Receipts': 'total_revenue_receipts', 'Total Own Source Revenue': 'own_source_revenue', 'Total Expenditure': 'total_expenditure',
      'Total Revenue Expenditure': 'revenue_expenditure', 'Capital Expenditure to Total Expenditure': 'capex_pct_of_total_exp', 'Total Debt': 'total_debt',
      'Total Assets': 'total_assets', 'Own Source Revenue to Total Revenue Receipts': 'osr_pct_of_revenue', 'Revenue Grants to Total Revenue Receipts': 'grants_pct_of_revenue'}
cmp = collections.defaultdict(lambda: collections.defaultdict(dict)); taxlabels = collections.Counter()
for f in glob.glob(f'{R}/compare/*.json'):
    for blk in json.load(open(f))['resp'] if isinstance(json.load(open(f))['resp'], list) else []:
        kt = blk.get('keyType')
        for row in blk.get('data', []):
            ind = row.get('indicator')
            if kt == 'keyNumbers': key = KN.get(ind)
            else:
                key = 'tax:' + ind if ind else None
            if not key: continue
            for k, v in row.items():
                m = re.match(r'^([0-9a-f]{24})_(\d{4})_(\d{2})$', k)
                if m and num(v) is not None:
                    cmp[m.group(1)][f'{m.group(2)}-{m.group(3)}'][key] = num(v)
                    if kt != 'keyNumbers': taxlabels[ind] += 1
# 3) details
det = {}
for f in glob.glob(f'{R}/details/*.json'):
    d = json.load(open(f)).get('ulbDetails') or []
    if d: det[d[0]['_id']] = d[0]
old = {}
for f in glob.glob(f'{N}/money/ulbfin_*.json'):
    for u in json.load(open(f))['ulbs']: old[u['cf_ulb_id']] = u
# 4) credit ratings and market readiness
def nk(s): return re.sub(r'(municipal corporation|municipal council|nagar palika parishad|nagar palika|nagar nigam|nagar panchayat|municipality|town panchayat|corporation|city|cantonment board|cantt|m\.?corp\.?|\(.*?\))', '', (s or '').lower()).replace('&', 'and').replace(' ', '').replace('.', '').replace('-', '')
cr = collections.defaultdict(list)
for x in json.load(open(f'{R}/credit-rating.json')):
    cr[(x['state'].lower().replace('&', 'and'), nk(x['ulb']))].append({'agency': x['agency'], 'rating': x['creditrating'], 'rating_status': x['status'], 'date': x['date']})
mr = {}
for yr in ('2022-23', '2023-24'):
    p = f'{R}/mr_table_{yr}.json'
    if os.path.exists(p):
        for x in json.load(open(p)): mr.setdefault((x['state'].lower(), nk(x['city'])), {})[yr] = {'score': x.get('score'), 'prev_score': x.get('prevScore'), 'population_category': x.get('populationCategory')}
mrd = {}
for f in glob.glob(f'{R}/mr/*.json'):
    d = json.load(open(f)); uid, yr = os.path.basename(f)[:-5].split('_')
    if 'sections' in d:
        pt = {}
        for s in d['sections']:
            for row in s['rows']:
                if 'Property tax' in row['name']: pt[row['name']] = {'score': row['score'], 'max': row['maxScore']}
        tot = sum(x['score'] for x in d.get('sectionScores', []) if isinstance(x.get('score'), (int, float)))
        mrd.setdefault(uid, {})[yr] = {'property_tax_scores': pt, 'total_score': tot}
SRC = 'https://www.cityfinance.in/'
counts = {}
nkc = collections.Counter((b['state'].lower(), nk(u['name'])) for b in allu.values() for u in b['ulbs'])
for cfst, blk in allu.items():
    st = CF2ECI.get(cfst, cfst)
    rows = []
    for u in blk['ulbs']:
        i = u['_id']; d = det.get(i, {}); o = old.get(i, {})
        series = {fy: bs[i][fy] for fy in YEARS if bs[i].get(fy) and (bs[i][fy].get('total_income') or bs[i][fy].get('total_expenditure'))}
        ledger = {fy: {k: x for k, x in v.items() if not k.startswith('tax:')} for fy, v in sorted(cmp[i].items()) if any(k in v for k in ('total_revenue_receipts', 'total_expenditure', 'own_source_revenue'))}
        ptax = {fy: {k[4:]: v for k, v in cmp[i][fy].items() if k.startswith('tax:')} for fy in cmp[i]}
        ptax = {fy: v for fy, v in sorted(ptax.items()) if v}
        latest_std = max(series) if series else None; latest_led = max(ledger) if ledger else None
        newest = max([y for y in (latest_std, latest_led) if y], default=None)
        rec = {'cf_ulb_id': i, 'ulb': d.get('lgdCode') or o.get('ulb'), 'ulb_census': d.get('censusCode') or o.get('ulb_census'), 'cf_code': u.get('code'),
               'name': u['name'], 'type': u.get('type'), 'st': LGD.get(st), 'st_name': NAME.get(st, blk['state']), 'dt_name': d.get('district') or o.get('dt_name'),
               'population': u.get('population'), 'wards': d.get('wards'), 'area_km2': u.get('area'), 'amrut_city': u.get('amrut'), 'slug': u.get('slug'),
               'newest_fy': newest, 'income_statement_fy': latest_std, 'income_statement': series.get(latest_std) if latest_std else None,
               'income_statement_series': {fy: {'total_income': v.get('total_income'), 'total_expenditure': v.get('total_expenditure')} for fy, v in series.items()},
               'ledger_key_numbers': ledger or None, 'tax_revenue_breakup': ptax or None,
               'credit_rating': (cr.get((blk['state'].lower().replace('&', 'and'), nk(u['name']))) if nkc[(blk['state'].lower(), nk(u['name']))] == 1 else None) or (d.get('creditRating') or None),
               'market_readiness': mr.get((blk['state'].lower(), nk(u['name']))) if nkc[(blk['state'].lower(), nk(u['name']))] == 1 else None, 'market_readiness_detail': mrd.get(i),
               'budget_vs_actual': None,
               'status': 'official' if (series or ledger) else 'np', 'source': f"{SRC}cities/{u.get('slug')}" if u.get('slug') else SRC, 'as_of': AS_OF}
        rows.append(rec)
    meta = {'st': LGD.get(st), 'st_abbr': st, 'st_name': NAME.get(st, blk['state']), 'n_ulbs': len(rows), 'n_with_figures': sum(r['status'] == 'official' for r in rows),
            'newest_fy_counts': dict(collections.Counter(r['newest_fy'] for r in rows if r['newest_fy'])),
            'source': 'CityFinance public API (www.cityfinance.in/api/v1): ulbs, dashboard/city/bs-is (standardised income statement), ledger/getCompareByIndicators (keyNumbers, taxRevenue), ledger/getUlbDetailsById, ledger/get-all-ulbs-market-readiness, ledger/market-readiness-data-by-ulb, /assets/files/credit-rating.json',
            'licence': 'CityFinance (MoHUA/NIUA) states no licence; treated as GODL-India', 'units': 'rupees as published; *_pct fields are percent',
            'fields': {'income_statement': 'standardised NMAM income statement for income_statement_fy (latest year with figures)', 'ledger_key_numbers': 'CityFinance ledger figures (audited/provisional accounts digitised by CityFinance) for 2021-22 to 2024-25 where present; this is where 2023-24 and 2024-25 appear',
                       'tax_revenue_breakup': 'tax revenue sub-heads (property tax etc.) from the compare tool', 'market_readiness': 'CityFinance Market Readiness score (out of 100) from the public table', 'market_readiness_detail': 'section scores incl. property tax demand/collection growth and current/arrear collection efficiency scores (scores, not percentages); fetched for every ULB with a market readiness score plus all gap-state ULBs',
                       'credit_rating': 'CityFinance credit rating list (agency, rating, status, date) matched by name and state', 'budget_vs_actual': 'null everywhere: CityFinance municipal-budgets module is hidden in production and publishes budget PDFs, not figures'},
            'as_of': AS_OF}
    if st == 'LD' and not rows: meta['note'] = 'CityFinance lists 0 ULBs for Lakshadweep (no statutory ULB).'
    json.dump({'meta': meta, 'ulbs': rows}, open(f'{OUT}/ulb_{st}.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    counts[st] = (len(rows), meta['n_with_figures'], meta['newest_fy_counts'])
if 'LD' not in allu:
    json.dump({'meta': {'st': 31, 'st_abbr': 'LD', 'st_name': 'Lakshadweep', 'n_ulbs': 0, 'note': 'CityFinance lists no ULB for Lakshadweep (no statutory urban local body; administered by panchayats).', 'as_of': AS_OF}, 'ulbs': []}, open(f'{OUT}/ulb_LD.json', 'w'))
json.dump(counts, open(f'{OUT}/raw/ulb_counts.json', 'w'), indent=0)
for k, v in sorted(counts.items()): print(k, v)
print('tax labels', taxlabels.most_common(12))
