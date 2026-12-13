import json, sys, collections
raw = json.load(open(sys.argv[1])); out = {}
for k, r in raw.items():
    out[k] = {"dt_name": r["dt_name"], "st": r["st"], "worst_hazard": r["worst_hazard"], "risk_band": r["risk_band"], "level": r["level"],
              "hazards": r["hazards"], "warnings": r["warnings"], "nearby_warnings": len(r.get("nearby_warnings") or []),
              "aqi": r["aqi"], "aqi_band": r["aqi_band"], "aqi_kind": r["aqi_kind"], "aqi_station_km": r["aqi_station_km"],
              "heat": {kk: vv for kk, vv in r["heat"].items() if vv is not None}, "point": [r["lat"], r["lon"]], "fetched": r["fetched"]}
fetched = sorted(v["fetched"] for v in out.values() if v["fetched"])
meta = {"source": "mugilu (urbanmorph/mugilu, code MIT), https://mugilu.live/c/{lat},{lon}.json", "point": "interior point (ST_PointOnSurface) of each LGD district polygon (bharatlas lgd_districts)",
        "fetched_from": fetched[0] if fetched else None, "fetched_to": fetched[-1] if fetched else None, "districts": len(out),
        "attribution": "Sources: CPCB (Govt. of India) via OAQ; Open-Meteo (CC-BY 4.0); ERA5 (Copernicus C3S) normals; NASA FIRMS; NDMA/IMD (SACHET); via mugilu",
        "disclaimer": "Informational only, not for medical, emergency, or safety-critical decisions. For official hazard warnings consult NDMA / IMD.",
        "notes": "worst_hazard = first official warning covering the point if any, else mugilu's ambient driver when its level > 0, else null (nothing above low). hazards = [hazard, level 1-3] above low. aqi_kind measured (station within 50 km) or modelled. A snapshot only: readings change every 15 to 60 minutes; the site should fetch live (CORS open).",
        "counts": {"worst_hazard": dict(collections.Counter(v["worst_hazard"] for v in out.values())), "risk_band": dict(collections.Counter(v["risk_band"] for v in out.values())), "with_official_warning": sum(1 for v in out.values() if v["warnings"])}}
json.dump({"meta": meta, "districts": out}, open(sys.argv[2], "w"), ensure_ascii=False, separators=(",", ":"))
print(json.dumps(meta["counts"]))
