import sys,pypdf,logging
logging.disable(logging.CRITICAL)
for f in sys.argv[1:]:
    try:
        r=pypdf.PdfReader(f,strict=False)
        out=[]
        for i,p in enumerate(r.pages):
            try: out.append(p.extract_text() or '')
            except Exception as e: out.append('')
        t='\n'.join(out); open(f[:-4]+'.txt','w').write(t); print(f.split('/')[-1],len(r.pages),len(t))
    except Exception as e: print(f.split('/')[-1],'ERR',str(e)[:80])
