"""NHAI 'Under Implementation' MIS PDF -> rows. Anchors on the data line (the one with the LOA / appointed dates)."""
import pdfplumber, sys, re, json
DATE = re.compile(r'^\d{1,2}[-./]\d{1,2}[-./]\d{2,4}$')
NUM = re.compile(r'^[\d,]+(\.\d+)?$')
LANE = re.compile(r'^(\d+L(/\d+L)*|Others|PS|\d+L/\d+L|6L/8L|\d+/\d+L|-)$', re.I)
def records(pg):
    words = pg.extract_words(x_tolerance=1.5)
    st = [w for w in words if w['text'] == 'State' and w['top'] < 200]
    cc = [w for w in words if w['text'] == 'Concessionaire' and w['top'] < 200]
    if not st or not cc: return []
    hdr_bottom = max([w['bottom'] for w in words if w['top'] < cc[0]['top'] + 30 and w['text'] in ('(Rs', 'Cr)', 'Contractor', 'Work', 'No.', 'Length', 'State', 'Concessionaire')])
    state_bound = (cc[0]['x1'] + st[0]['x0']) / 2 + 10
    nhh = [w for w in words if w['text'].startswith('NH') and w['top'] < 200]
    nh_hdr_x0 = nhh[0]['x0'] if nhh else None
    srh = [w for w in words if w['text'].startswith('Sr') and w['top'] < 200]
    sr_x1 = (srh[0]['x1'] + 12) if srh else 60
    body = sorted([w for w in words if w['top'] > hdr_bottom + 1 and not w['text'].startswith('Page')], key=lambda w: (w['top'], w['x0']))
    lines = []
    for w in body:
        if lines and abs(w['top'] - lines[-1]['top']) < 3: lines[-1]['w'].append(w); lines[-1]['bottom'] = max(lines[-1]['bottom'], w['bottom'])
        else: lines.append({'top': w['top'], 'bottom': w['bottom'], 'w': [w]})
    recs = []; prev = None
    for ln in lines:
        h = ln['bottom'] - ln['top']
        if prev is None or ln['top'] - prev['bottom'] > 1.2 * h: recs.append([ln])
        else: recs[-1].append(ln)
        prev = ln
    # split clusters holding several data lines: each line joins the nearest data line
    split = []
    for rec in recs:
        dls = [ln for ln in rec if any(DATE.match(w['text']) for w in ln['w'])]
        if len(dls) <= 1: split.append(rec); continue
        groups = {id(d): [] for d in dls}
        for ln in rec:
            d = min(dls, key=lambda d: abs(d['top'] - ln['top'])); groups[id(d)].append(ln)
        split.extend(groups[id(d)] for d in dls)
    recs = split
    out = []
    for rec in recs:
        allw = [w for ln in rec for w in ln['w']]
        dl = [ln for ln in rec if any(DATE.match(w['text']) for w in ln['w'])]
        if not dl: continue
        t = sorted(dl[0]['w'], key=lambda w: w['x0']); tx = [w['text'] for w in t]
        di = [i for i, s in enumerate(tx) if DATE.match(s)]
        first, last = di[0], di[-1]
        # length and NH sit before the first date
        li = first - 1 if first >= 1 and NUM.match(tx[first - 1]) else None
        nhi = (li - 1) if li is not None and li >= 1 else None
        ci = last + 1 if last + 1 < len(tx) and NUM.match(tx[last + 1]) else None
        j = (ci + 1) if ci is not None else last + 1
        mode = []
        while j < len(tx) and not LANE.match(tx[j]) and t[j]['x0'] < state_bound - 150: mode.append(tx[j]); j += 1
        lanes = []
        while j < len(tx) and LANE.match(tx[j]): lanes.append(tx[j]); j += 1
        conc_x0 = (t[j-1]['x1'] + 2) if j > 0 else state_bound
        if nhi is not None and nh_hdr_x0 and t[nhi]['x1'] < nh_hdr_x0 - 40: nhi = None
        nh_x0 = t[nhi]['x0'] if nhi is not None else (nh_hdr_x0 - 3 if nh_hdr_x0 else t[first]['x0'])
        conc = ' '.join(w['text'] for w in sorted(allw, key=lambda w: (round(w['top']), w['x0'])) if w['x0'] >= conc_x0 and (w['x0'] + w['x1']) / 2 < state_bound)
        state = ' '.join(w['text'] for w in sorted(allw, key=lambda w: (round(w['top']), w['x0'])) if (w['x0'] + w['x1']) / 2 >= state_bound)
        left = [w for w in sorted(allw, key=lambda w: (round(w['top']), w['x0'])) if w['x1'] < nh_x0 - 1]
        sr = None
        if left:
            mnx = min(w['x0'] for w in left)
            srw = [w for w in left if re.match(r'^\d+$', w['text']) and w['x1'] < sr_x1]
            if srw: sr = int(srw[0]['text']); left = [w for w in left if w is not srw[0]]
        out.append({'sr': sr, 'project': ' '.join(w['text'] for w in left), 'nh': tx[nhi] if nhi is not None else None,
                    'length_km': tx[li] if li is not None else None, 'dates': [tx[i] for i in di], 'cost_cr': tx[ci] if ci is not None else None,
                    'mode': ' '.join(mode), 'lanes': ' '.join(lanes), 'concessionaire': conc, 'state': state})
    return out
if __name__ == '__main__':
    rows = []
    with pdfplumber.open(sys.argv[1]) as pdf:
        for i, pg in enumerate(pdf.pages):
            for r in records(pg): r['page'] = i + 1; rows.append(r)
    json.dump(rows, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
    print(len(rows), sum(1 for r in rows if r['cost_cr']), sum(1 for r in rows if r['sr']))
    import random; random.seed(1)
    for r in random.sample(rows, 6): print(r)
