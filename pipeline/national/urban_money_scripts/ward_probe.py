import sys,concurrent.futures as cf; sys.path.insert(0,sys.argv[1])
from polite import Client
urls=sys.argv[2:]
def f(u):
    c=Client(timeout=25,retries=0)
    try:
        r=c.get(u); return f"{u} {r.status_code} {len(r.content)} {r.headers.get('content-type','')} :: {r.text[:200]!r}"
    except Exception as e: return f"{u} ERR {e!r}"[:300]
with cf.ThreadPoolExecutor(10) as ex:
    for x in ex.map(f,urls): print(x)
