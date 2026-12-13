import sys, re, json, pdfplumber
sys.path.insert(0, sys.argv[1]); from common import *
def rows(pdf_path, min_nums=4, pages=None, need=None):
    out={}
    with pdfplumber.open(pdf_path) as pdf:
        for pi,p in enumerate(pdf.pages):
            if pages is not None and pi not in pages: continue
            for t in p.extract_tables():
                if need and not any(need in str(x) for r in t[:6] for x in r): continue
                for r in t:
                    c=[re.sub(r'\s+','',str(x)) if x is not None else '' for x in r]
                    for j,x in enumerate(c[:3]):
                        a=abbr(re.sub(r'([a-z])([A-Z])',r'\1 \2',x),0.8) if x and not re.match(r'^[\d.,]+$',x) else None
                        if a:
                            nums=[num(y) for y in c[j+1:]]
                            nums=[n for n in nums if n is not None]
                            if len(nums)>=min_nums and a not in out: out[a]=nums
                            break
    return out
def text_rows(txt_path, min_nums=4):
    out={}
    for l in open(txt_path):
        m=re.match(r'\s*\d*\s*([A-Za-z][A-Za-z &]+?)\s+([\d.,\s]+)$',l)
        if m:
            a=abbr(m.group(1),0.85); nums=[num(x) for x in m.group(2).split()]
            nums=[n for n in nums if n is not None]
            if a and len(nums)>=min_nums and a not in out: out[a]=nums
    return out
