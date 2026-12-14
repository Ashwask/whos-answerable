#!/usr/bin/env python3
"""Run every weekly refresher, validate staged shards, promote the good ones, record the outcome.

Usage:  DATA_DIR=<repo>/data DATA_GOV_IN_KEY=<key> python3 refresh/run.py [--only name,name]

- Each refresher runs in its own process with a time cap (REFRESH_DEADLINE). A refresher that
  is blocked, unreachable or out of time is recorded as failed and the run continues.
- Refreshers that hit the same host run one after another; different hosts run in parallel.
- New shard files are written to a staging folder first and only replace the live shard if:
  JSON parses, no NaN/Infinity, same top-level type and keys as the old file, record count did
  not fall below the dataset's threshold, no em/en dashes, no personal email or mobile number.
- Writes refresh/last_run.json and updates in/freshness.json (Sources page "How current is each dataset").
"""
import argparse
import datetime
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C

# name: (module, function, host group, time cap seconds, freshness source URL, freshness display name)
REG = {
    "mplads": ("r_mplads", "refresh", "mplads.mospi.gov.in", 40 * 60, "https://mplads.mospi.gov.in/digigov/dashboard.html", None),
    "pmgsy_progress": ("r_pmgsy", "refresh", "api.data.gov.in", 8 * 60, "https://www.data.gov.in/resource/physical-financial-progress-pradhan-mantri-gram-sadak-yojna-pmgsy-date", None),
    "jjm_tap": ("r_jjm", "refresh", "api.data.gov.in", 30 * 60, "https://www.data.gov.in/catalog/jal-jeevan-mission-jjm", None),
    "mgnrega_watch": ("r_watch", "refresh_mgnrega", "api.data.gov.in", 4 * 60, "https://api.data.gov.in/resource/ee03643a-ee4c-48c2-ac30-9f2ff26ab722", None),
}
import r_watch  # noqa: E402
for _n, (_repo, _src) in r_watch.GITHUB.items():
    REG[_n] = ("r_watch", "refresh_github:" + _n, "api.github.com", 2 * 60, _src, None)

ALLOW_NEW = ("in/mp/",)  # folders where a new shard file may appear (a newly sworn-in MP)
PERSONAL_MAIL = re.compile(r"[\w.+-]+@(gmail|yahoo|ymail|hotmail|outlook|rediffmail|rediff|live|aol|icloud|protonmail)\.", re.I)
MOBILE = re.compile(r"(?<![\d/])(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?![\d/])")


def fresh_meta(name):
    mod = __import__(REG[name][0])
    return getattr(mod, "FRESH_NAME", None), getattr(mod, "SOURCE", REG[name][4])


# ---------------- child: run one refresher ----------------
def run_one(name, stage_dir, result_file):
    modname, fn, *_ = REG[name]
    stage = C.Stage(stage_dir)
    out = {"name": name}
    try:
        mod = __import__(modname)
        if ":" in fn:
            f, arg = fn.split(":")
            res = getattr(mod, f)(arg, stage)
        else:
            res = getattr(mod, fn)(stage)
        out.update(ok=True, result=res, files=stage.files)
    except C.Skip as e:
        out.update(ok=False, kind="skipped", error=str(e))
    except C.Blocked as e:
        out.update(ok=False, kind="failed", error=f"blocked: {e}")
    except C.Unreachable as e:
        out.update(ok=False, kind="failed", error=f"unreachable from runner: {e}")
    except C.OutOfTime as e:
        out.update(ok=False, kind="failed", error=f"time cap reached: {e}")
    except Exception as e:  # any bug or format change upstream
        out.update(ok=False, kind="failed", error=f"{type(e).__name__}: {e}"[:500])
    json.dump(out, open(result_file, "w"))


# ---------------- parent: validation ----------------
def _nan(x):
    raise ValueError("NaN/Infinity in JSON: " + x)


def walk_strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield k
            yield from walk_strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk_strings(v)


def shape(o):
    if isinstance(o, dict):
        return ("dict", tuple(sorted(o)))
    if isinstance(o, list):
        first = o[0] if o else None
        return ("list", tuple(sorted(first)) if isinstance(first, dict) else type(first).__name__)
    return (type(o).__name__,)


def validate(rel, staged_path, live_dir):
    raw = open(staged_path, "rb").read()
    new = json.loads(raw, parse_constant=_nan)
    text = raw.decode("utf-8")
    if "\u2014" in text or "\u2013" in text:
        raise ValueError(f"{rel}: em or en dash in output")
    for s in walk_strings(new):
        if PERSONAL_MAIL.search(s):
            raise ValueError(f"{rel}: personal email address in output")
        if MOBILE.search(s):
            raise ValueError(f"{rel}: mobile number pattern in output: {MOBILE.search(s).group(0)[:4]}...")
    live = os.path.join(live_dir, rel)
    if os.path.exists(live):
        old = json.load(open(live, encoding="utf-8"))
        if shape(old) != shape(new):
            raise ValueError(f"{rel}: top-level shape changed {shape(old)[:2]} -> {shape(new)[:2]}")
    else:
        if not rel.startswith(ALLOW_NEW):
            raise ValueError(f"{rel}: new file outside an allowed folder")
        sib = sorted(glob.glob(os.path.join(os.path.dirname(live), "*.json")))
        sib = [s for s in sib if not s.endswith("index.json")]
        if sib and shape(json.load(open(sib[0], encoding="utf-8"))) != shape(new):
            raise ValueError(f"{rel}: new file shape differs from its siblings")


LOCK = threading.Lock()


def run_group(names, args, results, stage_root):
    for name in names:
        cap = REG[name][3]
        sd = os.path.join(stage_root, name)
        os.makedirs(sd, exist_ok=True)
        rf = os.path.join(stage_root, name + ".result.json")
        env = dict(os.environ, REFRESH_DEADLINE=str(time.time() + cap), DATA_DIR=C.data_dir())
        t0 = time.time()
        try:
            subprocess.run([sys.executable, os.path.abspath(__file__), "--one", name, "--stage", sd, "--result", rf],
                           env=env, timeout=cap + 60, check=False)
            r = json.load(open(rf)) if os.path.exists(rf) else {"ok": False, "kind": "failed", "error": "refresher crashed without a result"}
        except subprocess.TimeoutExpired:
            r = {"ok": False, "kind": "failed", "error": f"time cap {cap // 60} min reached (likely unreachable from runner)"}
        r["seconds"] = round(time.time() - t0, 1)
        if r.get("ok"):
            res = r["result"]
            try:
                cc = res.get("count_check")
                if cc and cc[0] and cc[1] < cc[0] * cc[2]:
                    raise ValueError(f"record count fell from {cc[0]} to {cc[1]} (threshold {int(cc[2] * 100)}%)")
                for rel in r.get("files", []):
                    validate(rel, os.path.join(sd, rel), C.data_dir())
                with LOCK:
                    for rel in r.get("files", []):
                        dst = os.path.join(C.data_dir(), rel)
                        os.makedirs(os.path.dirname(dst), exist_ok=True)
                        tmp = dst + ".refresh-tmp"
                        shutil.copyfile(os.path.join(sd, rel), tmp)
                        os.replace(tmp, dst)
                r["status"] = "updated" if res.get("changed") else "unchanged"
            except Exception as e:
                r.update(ok=False, kind="failed", error=f"validation: {e}"[:500])
        if not r.get("ok"):
            r["status"] = r.get("kind", "failed")
        results[name] = r
        print(f"[{name}] {r['status']} in {r['seconds']} s {r.get('error') or ''}", flush=True)


def update_freshness(results):
    rel = "in/freshness.json"
    path = os.path.join(C.data_dir(), rel)
    F = json.load(open(path, encoding="utf-8"))
    for name, r in results.items():
        if not r.get("ok"):
            continue
        res = r["result"]
        fr = res.get("fresh") or {}
        fname, src = fresh_meta(name)
        src = REG[name][4]
        e = next((x for x in F if x.get("source") == src), None)
        watch = res.get("watch_only")
        if e is None:
            if watch:
                continue
            e = {"dataset": fname or name, "used_as_of": "", "latest_as_of": "", "refreshed": False, "path": "", "source": src}
            F.append(e)
        if watch:
            res["old_as_of"] = e.get("used_as_of")
            sha = (res.get("counts") or {}).get("latest_commit")
            if sha:
                res["counts"]["upstream_newer_than_shard"] = sha not in (e.get("used_as_of") or "")
        if fname and not watch:
            e["dataset"] = fname
        if "used_as_of" in fr:
            e["used_as_of"] = fr["used_as_of"]
        if "latest_as_of" in fr:
            e["latest_as_of"] = fr["latest_as_of"]
        if "path" in fr:
            e["path"] = fr["path"]
        if not watch:
            e["refreshed"] = r["status"] == "updated"
            e["note"] = f"Weekly automatic refresh on {C.today()}: {r['status']}."
    tmp = path + ".refresh-tmp"
    open(tmp, "w", encoding="utf-8").write(C.dumps(F))
    validate(rel, tmp, C.data_dir())
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--one")
    ap.add_argument("--stage")
    ap.add_argument("--result")
    ap.add_argument("--only")
    a = ap.parse_args()
    if a.one:
        return run_one(a.one, a.stage, a.result)
    names = [n for n in REG if not a.only or n in a.only.split(",")]
    groups = {}
    for n in names:
        groups.setdefault(REG[n][2], []).append(n)
    t0 = time.time()
    started = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    results = {}
    stage_root = tempfile.mkdtemp(prefix="wa-refresh-")
    th = [threading.Thread(target=run_group, args=(g, a, results, stage_root)) for g in groups.values()]
    for t in th:
        t.start()
    for t in th:
        t.join()
    fresh_err = None
    try:
        update_freshness(results)
    except Exception as e:
        fresh_err = f"{type(e).__name__}: {e}"
    shutil.rmtree(stage_root, ignore_errors=True)
    out = {"started": started, "finished": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
           "runtime_s": round(time.time() - t0, 1), "freshness_update_error": fresh_err, "datasets": {}}
    for n in names:
        r = results.get(n, {})
        res = r.get("result") or {}
        out["datasets"][n] = {"status": r.get("status", "failed"), "source": fresh_meta(n)[1], "old_as_of": res.get("old_as_of"),
                              "new_as_of": res.get("new_as_of"), "counts": res.get("counts"), "error": r.get("error"), "seconds": r.get("seconds")}
    json.dump(out, open(os.path.join(HERE, "last_run.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps({n: v["status"] for n, v in out["datasets"].items()}), "runtime", out["runtime_s"], "s")


if __name__ == "__main__":
    main()
