# Choose pages for tesseract: Part B (the abstract) located from the earlier Vision OCR layer (all/ocr/<base>/pNNN.tsv).
# Part B item 7 lists PAN numbers; the last page in the second half carrying a PAN pattern is taken as the Part B anchor.
# Selected: anchor-2 .. anchor+2. Fallback: last 8 pages. Pilot PDFs are OCRed in full separately.
# usage: python3 -I select_pages.py IN_LIST OUT_LIST
import sys, os, glob, re
VIS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'all', 'ocr')
PAN = re.compile(r'\b[A-Z]{5}[0-9]{4}[A-Z]\b')
out = []
for l in open(sys.argv[1]):
    pdf = l.strip()
    if not pdf: continue
    base = os.path.basename(pdf)[:-4]
    pages = sorted(glob.glob(os.path.join(VIS, base, 'p*.tsv')))
    n = len(pages)
    pan = [i + 1 for i, f in enumerate(pages) if i + 1 > n // 2 and PAN.search(open(f, errors='replace').read())]
    if pan:
        L = pan[-1]; sel = list(range(max(1, L - 2), min(n, L + 2) + 1))
    else:
        sel = list(range(max(1, n - 7), n + 1))
    out.append(pdf + ' ' + ','.join(map(str, sel)))
open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
print(len(out), sum(len(o.split(' ')[1].split(',')) for o in out))
