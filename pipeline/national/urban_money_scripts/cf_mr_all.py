"""Market readiness detail (property tax efficiency scores) for every ULB that has a market readiness score."""
import json, os, sys, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'money_scripts'))
from polite import Client
N = os.path.join(os.path.dirname(__file__), '..'); R = f'{N}/urban_money/raw/cf/mr'
c = Client(interval=1.15, timeout=120)
for f in sorted(glob.glob(f'{N}/urban_money/ulb_*.json')):
    for u in json.load(open(f))['ulbs']:
        mr = u.get('market_readiness') or {}
        for yr in [y for y in ('2023-24', '2022-23') if y in mr]:
            p = f"{R}/{u['cf_ulb_id']}_{yr}.json"
            if os.path.exists(p): continue
            r = c.get("https://www.cityfinance.in/api/v1/ledger/market-readiness-data-by-ulb", params={"ulbId": u['cf_ulb_id'], "year": yr})
            if r is None: continue
            json.dump(r.json() if 'json' in r.headers.get('content-type', '') else {"http": r.status_code}, open(p, 'w'))
            if 'sections' in r.text: break
    print('done', os.path.basename(f), flush=True)
