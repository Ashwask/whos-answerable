"""CityFinance public API fetch (same calls the cityfinance.in pages make). Checkpointed."""
import json, os, sys, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'money_scripts'))
from polite import Client
B = "https://www.cityfinance.in/api/v1/"
R = os.path.join(os.path.dirname(__file__), '..', 'urban_money', 'raw', 'cf')
c = Client(interval=1.1, timeout=120)
YEARS = ["2015-16","2016-17","2017-18","2018-19","2019-20","2020-21","2021-22","2022-23","2023-24","2024-25","2025-26"]
allu = json.load(open(f"{R}/all_ulbs.json"))['data']
GAP = ["WB","MN","ML","MZ","TR","LDK","LD","AN","DN"]
def save(p, obj): json.dump(obj, open(p, 'w'))
# known cf id -> lgd from existing ulbfin
known = set()
for f in glob.glob(os.path.join(os.path.dirname(__file__), '..', 'money', 'ulbfin_*.json')):
    for u in json.load(open(f))['ulbs']: known.add(u['cf_ulb_id'])
step = sys.argv[1] if len(sys.argv) > 1 else 'all'
if step in ('all', 'bsis'):
    os.makedirs(f"{R}/bsis", exist_ok=True)
    order = GAP + [s for s in allu if s not in GAP]
    for st in order:
        if st not in allu: continue
        ids = [u['_id'] for u in allu[st]['ulbs']]
        for i in range(0, len(ids), 20):
            p = f"{R}/bsis/{st}_{i//20:03d}.json"
            if os.path.exists(p): continue
            batch = ids[i:i+20]
            params = [("btnKey","incomeStatement"),("selectedUlb",batch[0])] + [("ulbIds",x) for x in batch] + [("years",y) for y in YEARS]
            r = c.get(B+"dashboard/city/bs-is", params=params)
            if r is None or r.status_code != 200: print("fail", st, i, r and r.status_code, flush=True); continue
            save(p, {"ids": batch, "resp": r.json()}); print("bsis", st, i, flush=True)
if step in ('all', 'details'):
    os.makedirs(f"{R}/details", exist_ok=True)
    order = GAP + [s for s in allu if s not in GAP]
    for st in order:
        for u in allu.get(st, {}).get('ulbs', []):
            p = f"{R}/details/{u['_id']}.json"
            if os.path.exists(p) or not u.get('slug') or (st not in GAP and u['_id'] in known): continue
            r = c.get(B+"ledger/getUlbDetailsById", params={"slug": u['slug']})
            if r is None or r.status_code != 200: print("fail det", u['slug'], flush=True); continue
            save(p, r.json())
        print("details done", st, flush=True)
