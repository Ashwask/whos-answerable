"""CityFinance phase 2: newest years via the compare tool (getCompareByIndicators), market readiness, ULB details. Checkpointed."""
import json, os, sys, glob
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'money_scripts'))
from polite import Client
B = "https://www.cityfinance.in/api/v1/"
R = os.path.join(os.path.dirname(__file__), '..', 'urban_money', 'raw', 'cf')
c = Client(interval=1.15, timeout=120)
allu = json.load(open(f"{R}/all_ulbs.json"))['data']
GAP = ["WB","MN","ML","MZ","TR","LDK","LD","AN","DN"]
ORDER = GAP + [s for s in allu if s not in GAP]
def save(p, o): json.dump(o, open(p, 'w'))
known = set()
for f in glob.glob(os.path.join(os.path.dirname(__file__), '..', 'money', 'ulbfin_*.json')):
    for u in json.load(open(f))['ulbs']: known.add(u['cf_ulb_id'])
BS = int(os.environ.get('BS', '20'))
def compare():
    os.makedirs(f"{R}/compare", exist_ok=True)
    for st in ORDER:
        ids = [u['_id'] for u in allu.get(st, {}).get('ulbs', [])]
        for i in range(0, len(ids), BS):
            for kt in ("keyNumbers", "taxRevenue"):
                p = f"{R}/compare/{kt}_{st}_{i//BS:03d}.json"
                if os.path.exists(p): continue
                batch = ids[i:i+BS]
                params = [("ulbIds", x) for x in batch] + [("years", y) for y in ("2021-22", "2022-23", "2023-24", "2024-25")] + [("keyType", kt)]
                r = c.get(B + "ledger/getCompareByIndicators", params=params)
                if r is None or r.status_code != 200: print("fail cmp", kt, st, i, r and r.status_code, flush=True); continue
                save(p, {"ids": batch, "resp": r.json()})
        print("compare done", st, flush=True)
def mr_table():
    for yr in ("2022-23", "2023-24"):
        p = f"{R}/mr_table_{yr}.json"
        if os.path.exists(p): continue
        rows = []; page = 1
        while True:
            r = c.get(B + "ledger/get-all-ulbs-market-readiness", params={"page": page, "limit": 200, "year": yr, "sortBy": "", "sortOrder": "", "city": "", "state": "", "debtKey": "", "populationCategory": ""})
            if r is None or r.status_code != 200: print("fail mr", yr, page, flush=True); break
            j = r.json(); rows += j.get("data", [])
            if page >= j.get("totalPages", 0): break
            page += 1
        save(p, rows); print("mr table", yr, len(rows), flush=True)
def details(states, skip_known):
    os.makedirs(f"{R}/details", exist_ok=True)
    for st in states:
        for u in allu.get(st, {}).get('ulbs', []):
            p = f"{R}/details/{u['_id']}.json"
            if os.path.exists(p) or not u.get('slug') or (skip_known and u['_id'] in known): continue
            r = c.get(B + "ledger/getUlbDetailsById", params={"slug": u['slug']})
            if r is None or r.status_code != 200: print("fail det", u['slug'], flush=True); continue
            save(p, r.json())
        print("details done", st, flush=True)
def mr_detail(states):
    os.makedirs(f"{R}/mr", exist_ok=True)
    for st in states:
        for u in allu.get(st, {}).get('ulbs', []):
            for yr in ("2023-24", "2022-23"):
                p = f"{R}/mr/{u['_id']}_{yr}.json"
                if os.path.exists(p): continue
                r = c.get(B + "ledger/market-readiness-data-by-ulb", params={"ulbId": u['_id'], "year": yr})
                if r is None: continue
                save(p, r.json() if r.headers.get('content-type', '').startswith('application/json') else {"http": r.status_code})
                if r.status_code == 200 and 'sections' in r.text: break
        print("mr done", st, flush=True)
step = sys.argv[1]
if step == 'test':
    ids = [u['_id'] for u in allu['MH']['ulbs'][:20]]
    r = c.get(B + "ledger/getCompareByIndicators", params=[("ulbIds", x) for x in ids] + [("years", "2023-24"), ("years", "2024-25"), ("keyType", "keyNumbers")])
    print(r.status_code, len(r.text), r.text[:300])
else:
    compare(); mr_table(); details(GAP, False); mr_detail(GAP); details([s for s in ORDER if s not in GAP], True)
    open(os.path.join(R, '..', 'cf_fetch.done'), 'w').write('done')
