import json, sys, time, urllib.request, urllib.error, os, datetime
PTS, OUT = sys.argv[1], sys.argv[2]
UA = "whos-answerable-civic/0.1 (transparency research)"
pts = json.load(open(PTS))
seen = set(); uniq = []
for p in pts:
    if p[0] in seen: continue
    seen.add(p[0]); uniq.append(p)
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
def slim(d):
    amb = d.get("ambient") or {}
    air = d.get("air") or {}
    heat = d.get("heat") or {}
    hvn = d.get("heat_vs_normal") or {}
    def w(x):
        return {k: x.get(k) for k in ("event","severity","certainty","area","issuer","until","identifier","headline","covers") if x.get(k) not in (None, "")}
    warns = [w(x) for x in (d.get("warnings") or [])]
    near = [w(x) for x in (d.get("nearby_warnings") or [])]
    hz = [h for h in (amb.get("hazards") or []) if h.get("level", 0) > 0]
    worst = None
    if warns:
        worst = "official warning: " + (warns[0].get("event") or "alert")
    elif amb.get("driver") and amb.get("level", 0) > 0:
        worst = amb.get("driver")
    return {
        "place": d.get("place"),
        "worst_hazard": worst,
        "risk_band": amb.get("risk_band"), "level": amb.get("level"),
        "hazards": [[h.get("hazard"), h.get("level")] for h in hz],
        "warnings": warns, "nearby_warnings": near,
        "aqi": air.get("aqi"), "aqi_band": air.get("band"), "aqi_kind": air.get("kind"),
        "aqi_station_km": (air.get("station") or {}).get("distance_km"),
        "heat": {"temp_c": heat.get("temp_c"), "apparent_c": heat.get("apparent_c"), "wet_bulb_c": heat.get("wet_bulb_c"),
                 "today_max_c": hvn.get("today_max_c"), "anomaly_c": hvn.get("anomaly_c")},
        "fetched": d.get("as_of"),
    }
errs = 0
n_new = 0
for i, (dt, name, st, stname, x, y) in enumerate(uniq):
    k = str(dt)
    if k in res: continue
    url = f"https://mugilu.live/c/{y:.4f},{x:.4f}.json"
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
        rec = slim(d); rec.update({"dt_name": name, "st": st, "lat": round(y, 4), "lon": round(x, 4)})
        res[k] = rec; errs = 0; n_new += 1
    except urllib.error.HTTPError as e:
        print("HTTP", e.code, dt, flush=True)
        if e.code == 429:
            print("RATE LIMITED, stopping", flush=True); break
        errs += 1
        time.sleep(10 * errs)
    except Exception as e:
        print("ERR", dt, repr(e)[:200], flush=True); errs += 1; time.sleep(10 * errs)
    if errs >= 5:
        print("too many errors, stopping", flush=True); break
    if n_new % 25 == 0:
        json.dump(res, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
        print(i, len(res), flush=True)
    dtm = time.time() - t0
    if dtm < 1.5: time.sleep(1.5 - dtm)
json.dump(res, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
print("DONE", len(res), flush=True)
