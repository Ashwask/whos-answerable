# Render PDF pages at 200 dpi (pdftoppm, grayscale PNG, as the pilot render step) and OCR each page with
# tesseract -l kan+eng --psm 6. Writes all3/ocr/<pdf base>/pNNN.txt and pNNN.tsv (word boxes). PNGs are deleted after OCR.
# usage: python3 -I ocr_tess.py LISTFILE [PSM]   (LISTFILE: one pdf path per line, optionally followed by a space and comma-separated page numbers)
import sys, os, subprocess, tempfile
from multiprocessing import Pool
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'all3', 'ocr')
PSM = sys.argv[2] if len(sys.argv) > 2 else '6'
SUF = '' if PSM == '6' else '_psm' + PSM
def npages(pdf):
    o = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    return int([l for l in o.split('\n') if l.startswith('Pages')][0].split()[-1])
def job(a):
    pdf, i = a
    base = os.path.basename(pdf)[:-4]
    d = os.path.join(OUT, base); os.makedirs(d, exist_ok=True)
    stem = os.path.join(d, 'p%03d%s' % (i, SUF))
    if os.path.exists(stem + '.txt') and os.path.exists(stem + '.tsv'): return 0
    with tempfile.TemporaryDirectory() as t:
        png = os.path.join(t, 'pg')
        subprocess.run(['pdftoppm', '-r', '200', '-gray', '-png', '-singlefile', '-f', str(i), '-l', str(i), pdf, png], check=True, capture_output=True)
        env = dict(os.environ, OMP_THREAD_LIMIT='1')
        subprocess.run(['tesseract', png + '.png', stem, '-l', 'kan+eng', '--psm', PSM, 'txt', 'tsv'], env=env, capture_output=True)
    return 1
if __name__ == '__main__':
    jobs = []
    for l in open(sys.argv[1]):
        l = l.strip()
        if not l: continue
        if ' ' in l:  # "pdf p1,p2,..." selects pages
            p, pg = l.split(' ', 1); jobs += [(p, int(i)) for i in pg.split(',')]
        else:
            jobs += [(l, i) for i in range(1, npages(l) + 1)]
    with Pool(int(os.environ.get('NPROC', '6'))) as pool:
        done = 0
        for k, r in enumerate(pool.imap_unordered(job, jobs, chunksize=2)):
            done += r
            if k % 200 == 0: print('pages', k, 'of', len(jobs), flush=True)
    print('finished', len(jobs), flush=True)
