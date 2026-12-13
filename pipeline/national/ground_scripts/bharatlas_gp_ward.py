# GP-level (per state) and ward-level aggregation of the pts table built by bharatlas_agg.py.
import duckdb, json, sys, os, time
BL, DB, OUTDIR, WARDDIR = sys.argv[1:5]
mode = sys.argv[5] if len(sys.argv) > 5 else "all"
c = duckdb.connect(DB)
c.execute("LOAD spatial; SET memory_limit='2GB'; SET threads=4; SET preserve_insertion_order=false")
P = lambda n: f"'{os.path.join(BL, n + '.parquet')}'"
G = lambda col: f"ST_GeomFromWKB(ST_AsWKB({col}))"
t0 = time.time()
def log(*a): print(f"[{time.time()-t0:6.0f}s]", *a, flush=True)
LGD2ECI = {1:"JK",2:"HP",3:"PB",4:"CH",5:"UK",6:"HR",7:"DL",8:"RJ",9:"UP",10:"BR",11:"SK",12:"AR",13:"NL",14:"MN",15:"MZ",16:"TR",17:"ML",18:"AS",19:"WB",20:"JH",21:"OD",22:"CG",23:"MP",24:"GJ",25:"DN",26:"DN",27:"MH",28:"AP",29:"KA",30:"GA",31:"LD",32:"KL",33:"TN",34:"PY",35:"AN",36:"TS",37:"LA",38:"DN"}
ECI2LGD = {}
for k, v in LGD2ECI.items(): ECI2LGD.setdefault(v, []).append(k)
FIELDS = ["health_total","health_sc","health_phc","health_chc","health_hosp","nhp_hospitals","schools_total","schools_govt","schools_no_drinking_water","schools_no_toilet","amrit_sarovars","landslides_recorded","rail_stations","police_station","seismic_zone","flood_events","protected_area"]
SQL_COUNTS = """select {key}, count(*) filter (where layer='health') ht, count(*) filter (where layer='health' and sub='sc'), count(*) filter (where layer='health' and sub='phc'),
  count(*) filter (where layer='health' and sub='chc'), count(*) filter (where layer='health' and sub='hosp'), count(*) filter (where layer='nhp_hospital'),
  count(*) filter (where layer='school'), count(*) filter (where layer='school' and sub='govt'), count(*) filter (where layer='school' and flag like '%no_water%'),
  count(*) filter (where layer='school' and flag like '%no_toilet%'), count(*) filter (where layer='amrit_sarovar'), count(*) filter (where layer='landslide'),
  count(*) filter (where layer='rail_station'), count(*) filter (where layer='metro_station'), count(*) filter (where layer='police_station')"""

if mode in ("all", "gp"):
    states = [s for s in sorted(os.listdir(os.path.join(os.path.dirname(OUTDIR.rstrip('/')), '..', 'app', 'data', 'gp'))) if len(s) == 2] if False else None
    states = sys.argv[6].split(",") if len(sys.argv) > 6 else None
    for st in states:
        codes = ",".join(str(x) for x in ECI2LGD[st])
        c.execute(f"""create or replace temp table gp as select gpcode::bigint gp, any_value(coalesce(lgd_name, gpname)) name, any_value(coalesce(dist_lgd_now, dt_lgd)) dt,
             {G('ST_Collect(list(ST_MakeValid(geometry)))')} g from {P('lgd_panchayats')} where st_lgd in ({codes}) and gpcode is not null and gpcode <> '' and try_cast(gpcode as bigint) > 0 group by 1""")
        n = c.execute("select count(*) from gp").fetchone()[0]
        if n == 0: log(st, "no GP polygons"); continue
        c.execute("create or replace temp table gpc as select gp, ST_PointOnSurface(g) pt from gp")
        c.execute(f"""create or replace temp table spts as select p.* from ptsd p join dist d using (dt) where d.st in ({codes})
                     and p.layer in ('health','nhp_hospital','school','amrit_sarovar','landslide','rail_station','metro_station')""")
        rows = c.execute(SQL_COUNTS.format(key="gp.gp") + " from spts p join gp on ST_Intersects(gp.g, p.g) group by 1").fetchall()
        out = {}
        for r in rows:
            out[r[0]] = list(r[1:14]) + [None, None, None, None]
        def setf(gp, idx, v):
            if gp not in out: out[gp] = [0]*13 + [None, None, None, None]
            out[gp][idx] = v
        for gp, ps in c.execute(f"select gpc.gp, any_value(pp.ps) from gpc join police_poly pp on ST_Intersects(pp.g, gpc.pt) where pp.st = '{st}' group by 1").fetchall():
            setf(gp, 13, ps)
        for gp, z in c.execute("select gpc.gp, max(s.z) from gpc join seis s on ST_Intersects(s.g, gpc.pt) group by 1").fetchall():
            setf(gp, 14, z)
        for gp, k in c.execute("select gp.gp, count(distinct f.fid) from gp join flood f on ST_Intersects(f.g, gp.g) group by 1").fetchall():
            setf(gp, 15, k)
        for gp, nm in c.execute("select gp.gp, list(distinct pa.name) from gp join pa on ST_Intersects(pa.g, gp.g) group by 1").fetchall():
            setf(gp, 16, sorted(nm)[:3])
        # drop metro (index 13 in counts) -> keep schema compact: counts list is 13 long: ht,sc,phc,chc,hosp,nhp,sch,govt,nowater,notoilet,amrit,landslide,rail,(metro dropped)
        meta = {"st": st, "fields": ["gp"] + FIELDS, "gp_count_polygons": n, "gps_with_data": len(out),
                "notes": "Point counts by point-in-polygon against LGD gram panchayat polygons (bharatlas lgd_panchayats, NIC Bharatmaps). police_station: jurisdiction containing the GP's interior point (only AP, BR, DL, TN, TS publish boundaries). seismic_zone: BIS IS 1893 zone at GP interior point. flood_events: India Flood Inventory events (1967-2020) whose polygon touches the GP. protected_area: up to 3 sanctuaries/national parks overlapping the GP. JJM anganwadi/school/water-source counts are already in app/data/gp (jjm_breakdown) and are not repeated.",
                "built": "2026-12-12"}
        rows = [[gp] + v[:13] + v[14:] if False else [gp] + v[:13] + v[13:] for gp, v in sorted(out.items())]
        json.dump({"meta": meta, "rows": rows}, open(os.path.join(OUTDIR, f"gp_ground_{st}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
        log(st, n, len(out))

if mode in ("all", "ward", "sbm"):
    import glob
    KEYS = ["ward_lgd_code", "LGD_WardCode", "lgd_code", "Ward_No", "WARD_NO", "ward_no", "wardnum", "wardcode", "Ward No", "Ward Num", "2011WardNumbers", "Ward_name", "WARD", "Name", "name2", "PRABHAG_NO", "AdminNo", "id2", "objectid"]
    NAMES = ["ward_lgd_name", "KGISWardName", "WardName", "Ward Name", "wardname", "ward_name", "ward", "Name1", "name", "Name", "lgd_name", "WARD", "Field"]
    files = sorted(glob.glob(os.path.join(WARDDIR, "wards_*.geojson"))) + [os.path.join(WARDDIR, "electoral_wards_mumbai_2017.geojson")]
    for f in (files if mode != "sbm" else []):
        city = os.path.basename(f).replace(".geojson", "").replace("wards_", "")
        c.execute(f"create or replace temp table w as select row_number() over () rid, * from ST_Read('{f}')")
        cols = [x[0] for x in c.execute("describe w").fetchall()]
        gcol = [x for x in cols if x in ("geom", "geometry")][0]
        k = next((x for x in KEYS if x in cols), None)
        nm = next((x for x in NAMES if x in cols), None)
        c.execute(f"""create or replace temp table wg as select rid, trim(cast({'"'+k+'"' if k else 'rid'} as varchar)) wk, {('trim(cast("'+nm+'" as varchar))') if nm else 'null'} wn, try(ST_GeomFromWKB(ST_AsWKB(ST_MakeValid("""+gcol+""")))) g from w"""); c.execute("delete from wg where g is null")
        bbox = c.execute("select min(ST_XMin(g)), min(ST_YMin(g)), max(ST_XMax(g)), max(ST_YMax(g)) from wg").fetchone()
        c.execute(f"""create or replace temp table wp as select * from ptsd where layer in ('health','nhp_hospital','school','amrit_sarovar','landslide','rail_station','metro_station','police_station')
                      and ST_X(g) between {bbox[0]} and {bbox[2]} and ST_Y(g) between {bbox[1]} and {bbox[3]}""")
        rows = c.execute(SQL_COUNTS.format(key="wg.rid") + " from wp p join wg on ST_Intersects(wg.g, p.g) group by 1").fetchall()
        cnt = {r[0]: list(r[1:]) for r in rows}
        wards = {}
        for rid, wk, wn in c.execute("select rid, wk, wn from wg order by rid").fetchall():
            key = (wk or str(rid)).replace("\n", " ").strip()
            key = key[:-2] if key.endswith(".0") else key
            if key in wards: key = f"{key}#{rid}"
            v = cnt.get(rid, [0]*15)
            wards[key] = {"name": (wn or "").replace("\n", " ").strip() or None, "c": v}
        meta = {"city": city, "source_file": os.path.basename(f), "ward_key": k or "row order", "name_field": nm,
                "fields": ["health_total","health_sc","health_phc","health_chc","health_hosp","nhp_hospitals","schools_total","schools_govt","schools_no_drinking_water","schools_no_toilet","amrit_sarovars","landslides_recorded","rail_stations","metro_stations","police_stations"],
                "notes": "Counts of points inside each ward polygon. police_stations counts station jurisdiction interior points (only Delhi, Hyderabad region and Tamil Nadu cities, Andhra cities have them).", "built": "2026-12-12"}
        json.dump({"meta": meta, "wards": wards}, open(os.path.join(OUTDIR, f"ward_ground_{city}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
        log(city, len(wards), k, nm)
    # national SBM wards, sharded by state
    sbm = os.path.join(WARDDIR, "sbm_wards.parquet")
    c.execute(f"""create or replace temp table sw as select row_number() over () rid, try_cast(statecode as int) stc, ulbcode, ulbname, wardcode, wardname, try(ST_GeomFromWKB(ST_AsWKB(ST_MakeValid(geometry)))) g from '{sbm}' where geometry is not null"""); c.execute("delete from sw where g is null")
    for stc in [r[0] for r in c.execute("select distinct stc from sw where stc is not null order by 1").fetchall()]:
        st = LGD2ECI.get(stc)
        if not st: continue
        c.execute(f"create or replace temp table sws as select * from sw where stc = {stc}")
        bbox = c.execute("select min(ST_XMin(g)), min(ST_YMin(g)), max(ST_XMax(g)), max(ST_YMax(g)) from sws").fetchone()
        c.execute(f"""create or replace temp table wp as select * from ptsd where layer in ('health','nhp_hospital','school','amrit_sarovar','landslide','rail_station','metro_station','police_station')
                      and ST_X(g) between {bbox[0]} and {bbox[2]} and ST_Y(g) between {bbox[1]} and {bbox[3]}""")
        rows = c.execute(SQL_COUNTS.format(key="sws.rid") + " from wp p join sws on ST_Intersects(sws.g, p.g) group by 1").fetchall()
        cnt = {r[0]: list(r[1:]) for r in rows}
        ulbs = {}
        for rid, ulb, uname, wc, wn in c.execute("select rid, ulbcode, ulbname, wardcode, wardname from sws order by ulbcode, rid").fetchall():
            u = ulbs.setdefault(ulb, {"name": uname, "wards": {}})
            key = (wc or str(rid)).strip()
            if key in u["wards"]: key = f"{key}#{rid}"
            u["wards"][key] = [wn] + cnt.get(rid, [0]*15)
        meta = {"st": st, "source": "SBM (Urban) ward boundaries via bharatlas sbm_wards (CC0 from compiler; credit DataMeet and SBM-U, MoHUA)",
                "fields": ["ward_name","health_total","health_sc","health_phc","health_chc","health_hosp","nhp_hospitals","schools_total","schools_govt","schools_no_drinking_water","schools_no_toilet","amrit_sarovars","landslides_recorded","rail_stations","metro_stations","police_stations"],
                "keys": "ulbs keyed by SBM/LGD ULB code; wards keyed by SBM ward code", "built": "2026-12-12"}
        json.dump({"meta": meta, "ulbs": ulbs}, open(os.path.join(OUTDIR, f"ward_ground_sbm_{st}.json"), "w"), ensure_ascii=False, separators=(",", ":"))
        log("sbm", st, len(ulbs), sum(len(u["wards"]) for u in ulbs.values()))
