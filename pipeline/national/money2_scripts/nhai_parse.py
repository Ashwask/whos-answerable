"""Parse NHAI MIS PDFs (Under Implementation / Awarded but not started) into rows using word positions."""
import pdfplumber, sys, re, json
HDR = ['Sr', 'Project', 'NH', 'Length', 'LOA', 'Appointed', 'Cost', 'Mode', 'Lanes', 'Concessionaire', 'State']
def header_cols(words):
    # find header anchors on this page
    keys = {'Sr.': 'sr', 'Project': 'project', 'NH(New)': 'nh', 'NH': 'nh', 'Mode': 'mode', 'Lanes': 'lanes', 'Concessionaire': 'conc', 'State': 'state', 'LOA': 'loa', 'Appointed': 'appt'}
    pos = {}
    for w in words:
        k = keys.get(w['text'])
        if k and k not in pos and w['top'] < 200: pos[k] = ((w['x0'] + w['x1']) / 2, w['bottom'])
    return pos
def parse(fn):
    out = []
    with pdfplumber.open(fn) as pdf:
        for pi, pg in enumerate(pdf.pages):
            words = pg.extract_words(keep_blank_chars=False, use_text_flow=False, x_tolerance=1.5)
            pos = header_cols(words)
            if 'conc' not in pos or 'state' not in pos: continue
            hb = max(b for _, b in pos.values()) + 30
            # body words: below header block
            body = [w for w in words if w['top'] > hb - 25 and not re.match(r'Page$|^\d+$', w['text']) or (w['top'] > hb - 25 and w['x1'] < pos['project'][0] - 20)]
            body = [w for w in words if w['top'] > hb - 25]
            # header block ends at the 'Cost (Rs Cr)' line; find the lowest header-ish word
            hdr_bottom = max([w['bottom'] for w in words if w['text'] in ('(Rs', 'Cr)', 'Contractor', 'Work', 'No.', 'Length') and w['top'] < 220] or [0])
            body = [w for w in words if w['top'] > hdr_bottom + 1 and not (w['text'].startswith('Page'))]
            if not body: continue
            # cluster lines
            body.sort(key=lambda w: (round(w['top']), w['x0']))
            lines = []
            for w in body:
                if lines and abs(w['top'] - lines[-1]['top']) < 3: lines[-1]['w'].append(w)
                else: lines.append({'top': w['top'], 'bottom': w['bottom'], 'w': [w]})
            # group lines into records by vertical gaps
            recs = []; prev = None
            for ln in lines:
                h = ln['bottom'] - ln['top']
                if prev is None or ln['top'] - prev['bottom'] > 1.2 * h: recs.append([ln])
                else: recs[-1].append(ln)
                prev = ln
            # column boundaries: midpoints between header centres (ordered by x)
            cx = sorted(pos.items(), key=lambda kv: kv[1][0])
            names = [k for k, _ in cx]; centres = [v[0] for _, v in cx]
            bounds = [(centres[i] + centres[i + 1]) / 2 for i in range(len(centres) - 1)]
            for rec in recs:
                cells = {n: [] for n in names}
                for ln in rec:
                    for w in sorted(ln['w'], key=lambda w: w['x0']):
                        c = (w['x0'] + w['x1']) / 2
                        i = sum(1 for b in bounds if c > b)
                        cells[names[i]].append(w['text'])
                row = {k: ' '.join(v).strip() for k, v in cells.items()}
                row['_page'] = pi + 1
                out.append(row)
    return out
if __name__ == '__main__':
    rows = parse(sys.argv[1])
    json.dump(rows, open(sys.argv[2], 'w'), ensure_ascii=False, indent=0)
    print(len(rows))
    for r in rows[:6]: print(r)
