#!/usr/bin/env python3
"""Build the LGD code lookup used by the #/lgd/<code> deep-link route.

Writes into <DATA_DIR>/gp/lgd/:
  d.json        {district_lgd: [state_abbr, district_name]}          from gp/<AB>/index.json
  g/<ppp>.json  {"AB/dt": [gp_lgd, ...]}  sharded by the first three digits of the
                six-digit (zero-padded) gram panchayat code        from gp/<AB>/<dt>.json
  b/<n>.json    {block_lgd: [state_abbr, district_lgd, block_name]} sharded by block_lgd // 1000,
                from the LGD_Blocks parquet published by india-geodata (CC BY 4.0), only
                when that file is given

Usage:
  python3 tools/build_lgd_index.py DATA_DIR [LGD_Blocks.parquet]
"""
import glob, json, os, sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
DATA = os.path.abspath(sys.argv[1])
PARQ = sys.argv[2] if len(sys.argv) > 2 else None
OUT = os.path.join(DATA, 'gp', 'lgd')
os.makedirs(os.path.join(OUT, 'g'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'b'), exist_ok=True)

def dump(path, obj):
    with open(path, 'w') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))

# 1. districts: prefer the state that lists the district itself over a border listing
d = {}
for f in sorted(glob.glob(os.path.join(DATA, 'gp', '*', 'index.json'))):
    idx = json.load(open(f))
    for x in idx['dists']:
        k = str(x['dt'])
        if k in d and not x.get('other'):
            d[k] = [idx['ab'], x['n']]
        elif k not in d:
            d[k] = [idx['ab'], x['n']]
dump(os.path.join(OUT, 'd.json'), d)

# 2. gram panchayats, sharded by code prefix
shards = {}
n = 0
for f in sorted(glob.glob(os.path.join(DATA, 'gp', '*', '[0-9]*.json'))):
    ab = os.path.basename(os.path.dirname(f))
    dt = os.path.splitext(os.path.basename(f))[0]
    for g in json.load(open(f))['gps']:
        code = int(g[0])
        key = str(code).zfill(6)[:3]
        shards.setdefault(key, {}).setdefault(f'{ab}/{dt}', []).append(code)
        n += 1
for old in glob.glob(os.path.join(OUT, 'g', '*.json')):
    os.remove(old)
for key, obj in shards.items():
    dump(os.path.join(OUT, 'g', key + '.json'), obj)

# 3. blocks, from the india-geodata LGD_Blocks parquet (attributes only)
nb = 0
if PARQ:
    import pyarrow.parquet as pq
    st2ab = json.load(open(os.path.join(DATA, 'gp', 'states.json')))
    t = pq.ParquetFile(PARQ).read(columns=['block_lgd', 'dist_lgd', 'state_lgd', 'block_name']).to_pylist()
    b = {}
    for r in t:
        ab = st2ab.get(str(r['state_lgd']))
        if not ab or not r['block_lgd']:
            continue
        name = ' '.join(w.capitalize() for w in str(r['block_name'] or '').split())
        b.setdefault(r['block_lgd'] // 1000, {})[str(r['block_lgd'])] = [ab, r['dist_lgd'], name]
        nb += 1
    for old in glob.glob(os.path.join(OUT, 'b', '*.json')):
        os.remove(old)
    for k, obj in b.items():
        dump(os.path.join(OUT, 'b', f'{k}.json'), obj)

print(f'lgd index: {len(d)} districts, {n} gram panchayats in {len(shards)} shards, {nb} blocks')
