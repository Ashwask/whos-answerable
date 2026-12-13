#!/usr/bin/env python3
"""Polite fetcher: fetch.py URL OUTFILE [timeout]. One request at a time per host across all processes, >=1.2s apart.
Prints: STATUS final_url bytes content-type. Exit 0 on 2xx else 1. Stops (exit 3) and records host if 403/429."""
import sys, os, time, fcntl, urllib.request, urllib.parse, ssl
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'smartcities', 'more', '.locks')
UA = "whos-answerable-civic/0.1 (transparency research)"
url, out = sys.argv[1], sys.argv[2]
timeout = float(sys.argv[3]) if len(sys.argv) > 3 else 60
host = urllib.parse.urlparse(url).hostname or 'x'
os.makedirs(BASE, exist_ok=True)
blocked = os.path.join(BASE, host + '.blocked')
if os.path.exists(blocked) and time.time() - os.path.getmtime(blocked) < 1800:
    print("SKIP host recently returned 403/429:", host); sys.exit(3)
lk = open(os.path.join(BASE, host + '.lock'), 'a+')
fcntl.flock(lk, fcntl.LOCK_EX)
try:
    tf = os.path.join(BASE, host + '.t')
    try: last = float(open(tf).read())
    except Exception: last = 0
    wait = last + 1.2 - time.time()
    if wait > 0: time.sleep(wait)
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*'})
    try:
        r = urllib.request.urlopen(req, timeout=timeout, context=ssl.create_default_context())
        data = r.read(); code = r.status; final = r.geturl(); ct = r.headers.get('Content-Type', '')
    except urllib.error.HTTPError as e:
        code = e.code; data = e.read() if hasattr(e, 'read') else b''; final = url; ct = ''
    except Exception as e:
        open(tf, 'w').write(str(time.time()))
        print("ERR", type(e).__name__, str(e)[:200]); sys.exit(2)
    open(tf, 'w').write(str(time.time()))
finally:
    fcntl.flock(lk, fcntl.LOCK_UN)
if code in (403, 429):
    open(blocked, 'w').write(str(code))
    print(code, "host marked blocked for 30 min:", host); sys.exit(3)
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
open(out, 'wb').write(data)
print(code, final, len(data), ct)
sys.exit(0 if 200 <= code < 300 else 1)
