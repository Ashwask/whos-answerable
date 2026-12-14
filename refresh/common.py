"""Shared helpers for the weekly refreshers (Python 3 standard library only).

Polite fetching: one request at a time per host, at least 1.2 s apart, a clear
User-Agent, timeouts, retries with exponential backoff on 429/5xx/network
errors, TLS verification on (Python default). A 403 or a captcha page stops the
refresher; nothing here tries to get around a block.
"""
import datetime
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LOOKUPS = os.path.join(HERE, "lookups")
UA = "whos-answerable-civic/0.2 (weekly transparency refresh; https://github.com/Ashwask/whos-answerable)"
MIN_INTERVAL = 1.2


def data_dir():
    return os.path.abspath(os.environ.get("DATA_DIR") or os.path.join(HERE, "..", "data"))


def today():
    return datetime.date.today().isoformat()


class Blocked(Exception):
    pass


class Unreachable(Exception):
    pass


class OutOfTime(Exception):
    pass


def deadline():
    d = os.environ.get("REFRESH_DEADLINE")
    return float(d) if d else None


def check_time():
    d = deadline()
    if d and time.time() > d:
        raise OutOfTime("per-dataset time cap reached")


_last = {}


def fetch(url, data=None, headers=None, timeout=120, retries=4, method=None):
    """Return response bytes. data: bytes for POST. Raises Blocked / Unreachable / OutOfTime."""
    host = urllib.parse.urlparse(url).netloc
    h = {"User-Agent": UA, "Accept-Encoding": "identity"}
    h.update(headers or {})
    err = None
    for attempt in range(retries + 1):
        check_time()
        wait = MIN_INTERVAL - (time.monotonic() - _last.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        _last[host] = time.monotonic()
        try:
            req = urllib.request.Request(url, data=data, headers=h, method=method)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read()
            _last[host] = time.monotonic()
            low = body[:4000].lower()
            if b"captcha" in low and b"<html" in low:
                raise Blocked("captcha page at " + host)
            return body
        except urllib.error.HTTPError as e:
            _last[host] = time.monotonic()
            if e.code in (401, 403):
                raise Blocked(f"HTTP {e.code} from {host}")
            if e.code == 429 or e.code >= 500:
                err = f"HTTP {e.code}"
            else:
                raise Unreachable(f"HTTP {e.code} from {host}")
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
            _last[host] = time.monotonic()
            reason = getattr(e, "reason", e)
            if "CERTIFICATE" in str(reason).upper():
                raise Unreachable(f"TLS error from {host}: {reason}")
            err = f"network: {reason!r}"
        if attempt < retries:
            time.sleep(min(60, 3 * 2 ** attempt))
    raise Unreachable(f"{host}: {err} after {retries + 1} tries")


def fetch_json(url, **kw):
    return json.loads(fetch(url, **kw).decode("utf-8", "replace"))


# ---------------- shard I/O ----------------
DASHES = {"\u2014": "-", "\u2013": "-"}


def dumps(obj, ensure_ascii=False):
    s = json.dumps(obj, ensure_ascii=ensure_ascii, separators=(",", ":"), allow_nan=False)
    for a, b in DASHES.items():
        s = s.replace(a, b)
    return s


def read_shard(rel, base=None):
    """Return (obj, bytes, ensure_ascii) for a shard under DATA_DIR (or base)."""
    p = os.path.join(base or data_dir(), rel)
    b = open(p, "rb").read()
    obj = json.loads(b)
    ea = all(c < 128 for c in b) and b"\\u" in b
    return obj, b, ea


class Stage:
    """Collects new shard contents; run.py validates and promotes them."""

    def __init__(self, root):
        self.root = root
        self.files = []

    def write(self, rel, obj, ensure_ascii=False):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(dumps(obj, ensure_ascii))
        self.files.append(rel)


def ordered_like(old, new):
    """Dict with the old key order first (unchanged keys keep position), new keys appended."""
    out = {k: new[k] for k in old if k in new}
    for k in new:
        if k not in out:
            out[k] = new[k]
    return out


def lookup(name):
    return json.load(open(os.path.join(LOOKUPS, name), encoding="utf-8"))


def data_gov_key():
    return (os.environ.get("DATA_GOV_IN_KEY") or "").strip() or None


class Skip(Exception):
    pass


def norm_text(s):
    return re.sub(r"\s+", " ", s or "").strip()
