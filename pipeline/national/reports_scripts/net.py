import time, urllib.request, urllib.parse, ssl, os, hashlib, json
UA = "whos-answerable-civic/0.1 (transparency research)"
_last = {}
CTX = ssl.create_default_context()

def get(url, binary=False, timeout=60, tries=3):
    host = urllib.parse.urlparse(url).netloc
    for t in range(tries):
        w = 1.1 - (time.time() - _last.get(host, 0))
        if w > 0:
            time.sleep(w)
        _last[host] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
                data = r.read()
                return data if binary else data.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(5 * (t + 1))
                continue
            raise
        except Exception:
            if t == tries - 1:
                raise
            time.sleep(3 * (t + 1))
    raise RuntimeError("failed " + url)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
