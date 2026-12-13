import sys, re, hashlib
sys.path.insert(0, sys.argv[1]); from polite import Client, Blocked
out = sys.argv[2]; c = Client(retries=1, timeout=30)
for u in sys.argv[3:]:
    try:
        r = c.get(u)
        fn = out + "/" + re.sub(r'[^A-Za-z0-9]+', '_', u)[:120]
        open(fn, "wb").write(r.content)
        t = re.search(rb'<title>(.*?)</title>', r.content, re.S)
        print(r.status_code, len(r.content), r.headers.get('content-type'), str(r.url)[:90], (t.group(1)[:80] if t else b''), flush=True)
    except Blocked as e: print("BLOCKED", u, e, flush=True)
    except Exception as e: print("ERR", u, repr(e)[:150], flush=True)
