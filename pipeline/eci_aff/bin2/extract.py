# Parse OCR text (bin/totext.py output) of a Form 26 affidavit into Part A / Part B figures.
# usage: python3 -I extract.py OCR_TXT   (prints JSON)
import re, sys, json, os

NIL = re.compile(r'^(nil|nill|nil\.|nii|ni|nie|nll|none|no|na|n\.a\.?|n/a|not applicable|not\s*applicable|zero|-+|0+|00/-|0/-|--|_+|x+|\.)$', re.I)

def money(cell):
    """Return (value or None, kind) where kind in num|nil|text."""
    c = cell.strip().strip('|').strip()
    if not c: return None, 'empty'
    c = re.sub(r'^[-*\s]+(?=[A-Za-z])|(?<=[A-Za-z])[-*\s\.]+$', '', c)
    if re.fullmatch(r'nil+|nii|ni1|n1l|-?no-?|none|not\s*app\w*|applicable', c, re.I): return 0.0, 'nil'
    if NIL.match(c): return 0.0, 'nil'
    c2 = re.sub(r'^(about|approx\w*\.?|aprox\w*)\s*', '', c, flags=re.I)
    c2 = re.sub(r'^(rs\.?|r\.s\.?|inr|[a-zđ]{1,3}\.)\s*', '', c2, flags=re.I)
    c2 = re.sub(r'(/-|/=|=00|-00|/-\s*only|only)$', '', c2.strip(), flags=re.I).strip()
    if ' ' in c2: return None, 'text'
    if not re.fullmatch(r'[0-9][0-9,\.]*', c2): return None, 'text'
    if ',' in c2 and not re.fullmatch(r'\d{1,3}(,\d{2})*,\d{3}(\.\d+)?|\d{1,3}(,\d{3})+(\.\d+)?', c2):
        return None, 'text'  # malformed grouping: usually a figure wrapped across two OCR lines
    s = c2.replace(',', '')
    if s.count('.') > 1:
        parts = s.split('.')
        if len(parts[-1]) == 2: s = ''.join(parts[:-1]) + '.' + parts[-1]
        else: s = ''.join(parts)
    elif s.count('.') == 1 and len(s.split('.')[1]) == 3:
        s = s.replace('.', '')  # 1.234 style thousand separator
    try:
        f = float(s)
        return (f, 'num') if f < 1e11 else (None, 'text')
    except ValueError: return None, 'text'

def cells(line):
    out = []
    for c in line.split(' | '):
        c = c.strip()
        v, k = money(c)
        if k == 'text':
            # cell may hold several numbers separated by spaces, e.g. "16655145.92 NA"
            subs = c.split()
            vs = [money(x) for x in subs]
            if len(subs) > 1 and all(kk in ('num', 'nil') for _, kk in vs):
                out += [(x, kk, s) for (x, kk), s in zip(vs, subs)]; continue
        out.append((v, k, c))
    return out

def numeric_cells(line):
    return [(v, k, c) for v, k, c in cells(line) if k in ('num', 'nil')]

def has_label(line):
    return any(k == 'text' and re.search(r'[A-Za-z]{3,}', c) for _, k, c in cells(line))

def collect(lines, i, ncols=6, maxlines=4, stop=None):
    """Collect numeric cells starting at line i, following wrapped continuation lines."""
    vals = []; bad = 0; used = []
    # label may sit one line below its figures, e.g. "(ix) | Rs.x | Rs.y" then "Gross Total | Rs.z"
    if i > 0 and any(v for v, k, c in numeric_cells(lines[i - 1])) and all(k != 'text' or re.fullmatch(r'\(?[ivxlІі1]+\)?', c, re.I) for v, k, c in cells(lines[i - 1])):
        i0 = i - 1
    else:
        i0 = i
    for j in range(i0, min(len(lines), i + maxlines)):
        L = lines[j]
        if L.startswith('====='): continue
        if j > i and stop and re.search(stop, L, re.I): break
        if j < i and not numeric_cells(L): continue
        nc = numeric_cells(L)
        # years and section numbers are not money: drop tiny integers that look like item numbers at line start
        if nc:
            vals += [v for v, k, c in nc]; used.append(j)
            bad += sum(1 for v, k, c in cells(L) if k == 'text' and re.search(r'\d', c) and not re.search(r'[A-Za-z]{3,}', c))
        elif vals:
            break
        if len(vals) >= ncols: break
    return vals[:ncols], bad, used

def ncols_near(lines, i):
    for j in range(i, max(0, i - 400), -1):
        L = lines[j].lower()
        if 'self' in L and 'spouse' in L:
            n = len(re.findall(r'self|spouse|huf|h\.u\.f|hof|dependent|dependant|dep', L))
            return max(2, min(7, n))
    return 6

def find(lines, pat, lo=0, hi=None, flags=re.I):
    hi = len(lines) if hi is None else hi
    for j in range(lo, hi):
        if re.search(pat, lines[j], flags): return j
    return None

EN_WORDS = re.compile(r'\b(pending|criminal|assets|liabilities|movable|immovable|spouse|dependent|candidate|details|total|declare|election|income|amount)\b', re.I)

def parse(txt):
    lines = txt.split('\n')
    n = len(lines)
    en_hits = len(EN_WORDS.findall(txt))
    lang = 'en' if en_hits >= 60 else 'kn'
    r = {'lang': lang, 'en_hits': en_hits, 'notes': []}
    # Part B start
    pb = None
    for j in range(int(n * 0.5), n):
        if re.search(r'PART\s*[-:]?\s*[-]?\s*B\b|ABSTRACT OF THE DETAILS', lines[j]):
            pb = j; break
    if pb is None:
        j = find(lines, r'^\(?11\)?\s*[\(\|]|^\(11\)', int(n * 0.6))
        pb = j
    r['partB_line'] = pb
    hiA = pb if pb else n
    def row(pat, lo=0, hi=None, alt=None, stop=None):
        j = find(lines, pat, lo, hi)
        if j is None and alt: j = find(lines, alt, lo, hi)
        if j is None: return None, None, 0
        nc = ncols_near(lines, j)
        v, bad, used = collect(lines, j, nc, stop=stop)
        return j, v, bad
    # ---- Part A assets
    jm, mv, bm = row(r'gross\s*total\s*val', 0, hiA)
    if jm is None or not mv:
        for j in range(0, hiA):
            if re.match(r'^\(?\s*[iíі1l]x\s*\)', lines[j], re.I) and numeric_cells(lines[j]) and any(v > 0 for v, k, c in numeric_cells(lines[j])):
                jm = j; mv, bm, _ = collect(lines, j, ncols_near(lines, j)); r['notes'].append('movable total by (ix) row position'); break
    ji, iv, bi = row(r'^\(?v[iі1l]\)?\s*\|\s*total\s*of\b|total\s*(of\s*)?current\s*market|current\s*market\s*value\s*of\s*\(?i\)?\s*to|value\s*of\s*\(i\)\s*to\s*\(v\)', jm or 0, hiA, stop=r'^\(8\)|liabilit')
    if ji is None or not iv:
        for j in range((jm or 0) + 1, hiA):
            if re.match(r'^\(?\s*v[iíі1l]\s*\)', lines[j], re.I) and numeric_cells(lines[j]) and any(v > 0 for v, k, c in numeric_cells(lines[j])):
                ji = j; iv, bi, _ = collect(lines, j, ncols_near(lines, j)); r['notes'].append('immovable total by (vi) row position'); break
    jl, lv, bl = row(r'grand\s*total\s*of\s*(all\s*)?(the\s*)?liabil|total\s*of\s*liabilit|grand\s*total\s*of\s*loans', ji or 0, hiA)
    jg = find(lines, r'grand\s*total\s*of\s*all\b(?!\s*liab)', (jl or ji or 0), hiA)
    gv = []; bg = 0
    if jg is not None and re.search(r'government|dues', ' '.join(lines[jg:jg + 2]), re.I):
        gv, bg, _ = collect(lines, jg, ncols_near(lines, jg))
    jd = find(lines, r'liabilities\s*(are\s*)?(in|under)\s*dispute|whether\s*any\s*other\s*liabil|are\s*in\s*dispute', (jl or ji or 0), hiA)
    dv = []
    if jd is not None:
        dv, _, _ = collect(lines, jd, ncols_near(lines, jd), maxlines=5, stop=r'^\(?9\)|profession|occupation')
    S = lambda v: round(sum(v)) if v else None
    r['A'] = {'movable': S(mv), 'immovable': S(iv), 'loans': S(lv), 'govt_dues': S(gv) if jg is not None else None,
              'disputed': S(dv) if jd is not None else None,
              'rows': {'movable': mv, 'immovable': iv, 'loans': lv, 'govt': gv, 'disputed': dv},
              'lines': {'movable': jm, 'immovable': ji, 'loans': jl, 'govt': jg, 'disputed': jd}, 'bad_cells': bm + bi + bl + bg}
    # Kannada / unlabeled liabilities: first nonzero row after immovable total that reappears in Part B
    if lv == [] or jl is None:
        later = {}
        for j in range((pb or int(n * 0.7)), n):
            t = tuple(round(v) for v, k, c in numeric_cells(lines[j]) if v)
            if t: later.setdefault(t, j)
        j8 = find(lines, r'^\(?8\)|details\s*of\s*liabilit|liabilities\s*/\s*dues', (ji or jm or 0), hiA)
        for j in range(j8 if j8 is not None else (ji or jm or 0) + 3, hiA):
            t = tuple(round(v) for v, k, c in numeric_cells(lines[j]) if v)
            if t and t in later and max(t) > 1000:
                r['A']['loans'] = sum(t); r['A']['lines']['loans'] = j; r['notes'].append('liabilities by repeated row (Part A row reappears in Part B)'); break
    # ---- Part A criminal: framed rows
    yes = no = 0; framed_rows = 0
    for j in range(0, hiA):
        if re.search(r'charges?\s*(have|has)?\s*been\s*fram', lines[j], re.I):
            framed_rows += 1
            seg = ' | '.join(lines[j:j + 3])
            seg = re.sub(r'whether\s*charges?.*?fram\w*|\(?mention\s*yes\s*or\s*no\)?|yes\s*or\s*no\)?|\(?mention|^\(?e\)?', ' ', seg, flags=re.I)
            for c in seg.split('|'):
                c = c.strip().lower()
                if re.fullmatch(r'yes\.?|yes,.*|yes\s.*', c): yes += 1
                elif re.fullmatch(r'no\.?|not\s*(yet)?\s*framed\.?|charges?\s*not\s*(yet)?\s*framed\.?|no,.*|not yet\.?', c): no += 1
    r['A']['framed_yes'] = yes; r['A']['framed_no'] = no; r['A']['framed_rows'] = framed_rows
    # ---- Part B
    B = {}
    VAL = re.compile(r'^[-*\s]*(\d{1,3}|nil|nill|no|none|zero|not\s*applicable|n\.?a\.?|no\s*case|no\s*cases)[-*\s\.]*(\(.*\))?$', re.I)
    def val_of(s):
        m = VAL.match(s.strip())
        if not m: return None
        g = m.group(1)
        return int(g) if g.isdigit() else 0
    def count_after(pat):
        j = find(lines, pat, pb if pb is not None else int(n * 0.6))
        if j is None: return None, None
        rem = re.split(pat, lines[j], flags=re.I)[-1]
        rem = re.sub(r'^[\s\|]*(criminal\s*)?(cases?|in\s*which\s*convicted|which\s*convicted|convicted)?', '', rem, flags=re.I)
        for c in [rem] + rem.split('|'):
            v = val_of(c.replace('|', ' '))
            if v is not None: return v, j
        for k in (j + 1, j + 2):
            if k >= n: break
            L = lines[k]
            if re.match(r'^\s*\(?\d{1,2}[\.\)]\s*\|', L) and not re.search(r'convicted', L, re.I): break
            for ci, c in enumerate(L.split('|')):
                c2 = re.sub(r'^\s*(cases?|in\s*which\s*convicted|which\s*convicted|convicted)\b', '', c, flags=re.I)
                v = val_of(c2)
                if v is not None and not (ci == 0 and re.match(r'^\s*\d{1,2}\.\s*$', c)): return v, j
        return None, j
    B['pending'], _ = count_after(r'total\s*n[uo]mber\s*of\s*pending|pending\s*criminal\s*cases?\b|pending\s*criminal')
    B['convictions'], _ = count_after(r'cases?\s*in\s*which\s*convicted|in\s*which\s*convicted|^\s*convicted|number\s*of\s*cases\s*in\s*which')
    if pb is not None:
        jb = find(lines, r'mov[e]?able', pb)
        B['movable'] = S(collect(lines, jb, ncols_near(lines, jb), maxlines=4)[0]) if jb is not None else None
        jbi = find(lines, r'immovable', jb or pb)
        B['immovable_row'] = S(collect(lines, jbi, ncols_near(lines, jbi), maxlines=2, stop=r'purchase')[0]) if jbi is not None else None
        ja = find(lines, r'approximate\s*current|current\s*market\s*pri', jbi or pb)
        B['current_market'] = S(collect(lines, ja, ncols_near(lines, ja), maxlines=3)[0]) if ja is not None else None
        jsa = find(lines, r'self.?acquired\s*assets', ja or pb); jin = find(lines, r'inherited\s*assets|inherited', (jsa or ja or pb) + 1 if (jsa or ja or pb) is not None else pb)
        B['self_acq'] = S(collect(lines, jsa, 6, maxlines=2, stop=r'inherited')[0]) if jsa is not None else None
        B['inherited'] = S(collect(lines, jin, 6, maxlines=3)[0]) if jin is not None else None
        jdis = find(lines, r'under\s*dispute', pb)
        hiL = jdis or n
        jlb = find(lines, r'liabilit', (jin or ja or jbi or pb), hiL)
        lo = jlb or pb
        jg2 = find(lines, r'government|govt', lo, hiL); jl2 = find(lines, r'loans?\s*from|financial', lo, hiL)
        B['govt'] = S(collect(lines, jg2, 6, maxlines=3, stop=r'loans?|financial')[0]) if jg2 is not None else None
        B['loans'] = S(collect(lines, jl2, 6, maxlines=3, stop=r'under\s*dispute|^10')[0]) if jl2 is not None else None
        if jdis is not None:
            jg3 = find(lines, r'government|govt', jdis, jdis + 6); jl3 = find(lines, r'loans?\s*from|financial', jdis, jdis + 8)
            B['disp_govt'] = S(collect(lines, jg3, 6, maxlines=3, stop=r'loans?|financial')[0]) if jg3 is not None else None
            B['disp_loans'] = S(collect(lines, jl3, 6, maxlines=3, stop=r'educat|qualification')[0]) if jl3 is not None else None
    r['B'] = B
    return r

if __name__ == '__main__':
    print(json.dumps(parse(open(sys.argv[1], errors='replace').read()), indent=1))

# ---- coordinate-based reading of Part B items 5 and 6 (value sits right of the label, often vertically offset)
WORDNUM = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
           'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17,
           'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'single': 1}
VALRE = re.compile(r'^[-*\s\(]*(\d{1,3}|nil+|no|none|zero|not\s*applicable|n\.?\s?a\.?|' + '|'.join(WORDNUM) + r')(?![\w\./])[\s\.\-*\)]*(\(\s*[a-z]+\s*\))?[\s\.]*((criminal\s*)?cases?\b.*|only|-)?$', re.I)

def cell_count(s):
    s = s.strip()
    if re.search(r'pending|convicted|number|total', s, re.I) and not re.match(r'^(\d{1,3}|' + '|'.join(WORDNUM) + r')\b', s, re.I): return None
    m = VALRE.match(s)
    if not m: return None
    g = m.group(1).lower()
    if g.isdigit(): return int(g)
    if g in WORDNUM: return WORDNUM[g]
    return 0

def tsv_counts(d):
    r = _tsv_counts(d, True)
    return r if r else _tsv_counts(d, False)

def _tsv_counts(d, strict):
    import glob
    pages = sorted(glob.glob(os.path.join(d, 'p*.tsv')))
    for f in reversed(pages):
        rows = []
        for l in open(f, errors='replace'):
            p = l.rstrip('\n').split('\t', 3)
            if len(p) == 4:
                try: rows.append((float(p[0]), float(p[1]), float(p[2]), p[3]))
                except ValueError: pass
        lp = [r for r in rows if re.search(r'pending\s*criminal|n[uo]mber\s*of\s*pending', r[3], re.I) and not re.search(r'political party|information', r[3], re.I) and (not strict or re.search(r'total|n[uo]mber', r[3], re.I))]
        lc = [r for r in rows if re.search(r'convicted', r[3], re.I) and not re.search(r'political party|paragraph|have not been|I have been', r[3], re.I)]
        if not lp: continue
        P = lp[-1]; C = [c for c in lc if c[0] > P[0] - 0.005]
        C = C[0] if C else None
        if C and not re.search(r'number|cases', C[3], re.I):
            up = [r for r in rows if C[0] - 0.03 < r[0] < C[0] and abs(r[1] - C[1]) < 0.06 and re.search(r'cases\s*in\s*which|number', r[3], re.I)]
            if up: C = up[-1]
        if not C:
            up = [r for r in rows if r[0] > P[0] + 0.005 and re.search(r'n[uo]mbers?\s*of\s*cases\s*in\s*which', r[3], re.I)]
            if up: C = up[0]
        def pick(lab, hi, lo=None):
            lo = lab[0] - 0.014 if lo is None else lo
            best = None
            for r in rows:
                if r is lab or r[1] < lab[1] + 0.12 or not (lo <= r[0] < hi): continue
                # value may share the label's own OCR line ("... cases | 01") handled by text parser
                v = cell_count(r[3])
                if v is None: continue
                dy = abs(r[0] - lab[0])
                if best is None or dy < best[0]: best = (dy, v, r[3], r[2], r[0])
            return best
        pv = pick(P, (C[0] - 0.002) if C else P[0] + 0.03)
        # the label text itself may end with the value: "...criminal cases 01" or "cases: NIL"
        tailp = re.split(r'cases?', P[3], flags=re.I)[-1] if re.search(r'cases?', P[3], re.I) else ''
        if not pv and tailp.strip(' :-|'): 
            v = cell_count(tailp.strip(' :-|'))
            if v is not None: pv = (0, v, P[3], P[2], P[0])
        cv = None
        if C:
            nxt = [r for r in rows if r[0] > C[0] + 0.004 and re.search(r'PAN|Income|^7\b', r[3])]
            lo_c = max(C[0] - 0.014, (pv[4] + 0.002) if pv else (P[0] + C[0]) / 2)
            cv = pick(C, min([r[0] for r in nxt] + [C[0] + 0.03]) - 0.002, lo_c)
            tailc = re.split(r'convicted', C[3], flags=re.I)[-1]
            if not cv and tailc.strip(' :-|.'):
                v = cell_count(tailc.strip(' :-|.'))
                if v is not None: cv = (0, v, C[3], C[2], C[0])
        return {'page': os.path.basename(f), 'pending': pv[1] if pv else None, 'pending_raw': pv[2] if pv else None,
                'convictions': cv[1] if cv else None, 'convictions_raw': cv[2] if cv else None}
    return None

def kn_counts(txt):
    """Kannada affidavits: Part B item rows '5 | <label> | 01' keep their digits even when the label is unreadable."""
    lines = txt.split('\n'); n = len(lines); out = {}
    for item, key in (('5', 'pending'), ('6', 'convictions')):
        for j in range(int(n * 0.55), n):
            m = re.match(r'^\(?0?' + item + r'[\.\)]?\s*\|\s*([^|]*?)\s*(?:\|\s*(.*))?$', lines[j])
            if not m: continue
            rest = (m.group(2) or '').strip()
            if not rest:
                continue
            last = rest.split('|')[-1].strip()
            mm = re.fullmatch(r'0?(\d{1,2})', last)
            if mm and not re.search(r'\d{3,}', m.group(1)):
                out[key] = int(mm.group(1)); out[key + '_raw'] = lines[j][:80]; break
    return out
