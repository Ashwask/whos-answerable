import sys, re, json, glob, collections
sys.path.insert(0, sys.argv[1]); dl = sys.argv[2]; gpf = sys.argv[3]; outf = sys.argv[4]
from fetchlib import tables
from matchlib import Matcher
M = Matcher(gpf)
rows = []
for f in sorted(glob.glob(dl + "/ctl*.html")):
    for t in tables(open(f).read()):
        if t and t[0][:5] == ['S. No.', 'District Name', 'Block Name', 'Panchayat Name', 'Village Id']:
            rows += [r for r in t[1:] if len(r) == 8 and r[0].isdigit()]
print("village rows", len(rows))
out = collections.defaultdict(lambda: [0, 0, 0, 0]); unm = collections.Counter(); how = collections.Counter(); gpmap = {}
for r in rows:
    _, d, b, p, vid, vn, hh, tap = r
    lgd, m = M.match(d, b, p); gpmap[(d, b, p)] = (lgd, m)
    hh = int(hh.replace(',', '') or 0); tap = int(tap.replace(',', '') or 0)
    if lgd is None: unm[(d, b, p)] += 1; continue
    how[m] += 1
    o = out[lgd]; o[0] += hh; o[1] += tap; o[3] += 1
    if hh > 0 and tap >= hh: o[2] += 1
print("matched villages", sum(how.values()), dict(how), "unmatched villages", sum(unm.values()), "unmatched gps", len(unm), "gps covered", len(out))
json.dump({"rows": out, "gpmap": [[*k, *v] for k, v in gpmap.items()], "unmatched": [[*k, v] for k, v in unm.most_common()]}, open(outf, "w"))
