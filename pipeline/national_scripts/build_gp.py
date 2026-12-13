"""National gram panchayat build, one state at a time (generalises villages_scripts/build.py
plus villages_scripts2/roads_extra.py). DuckDB + spatial, bharatlas parquets.

Modes (run each in its own process so memory is released between states):
  python3 -E -P build_gp.py map     <raw_dir> <out_geo_dir>   # PMGSY STATE_ID -> LGD state, spatially
  python3 -E -P build_gp.py mgnrega <raw_dir> <out_geo_dir>   # mgnrega.json, all districts
  python3 -E -P build_gp.py state   <raw_dir> <out_geo_dir> <st_lgd>
"""
import sys, json, time, os, re
import duckdb

MODE, RAW, OUT = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(os.path.dirname(OUT), "tmp")
os.makedirs(TMP, exist_ok=True)
BUILT = "2026-12-12"

# LGD state code -> (ECI abbreviation, name, name as written in sagy_panchayats)
STATES = {
    1: ("JK", "Jammu and Kashmir", "jammu & kashmir"), 2: ("HP", "Himachal Pradesh", "himachal pradesh"),
    3: ("PB", "Punjab", "punjab"), 4: ("CH", "Chandigarh", "chandigarh"), 5: ("UK", "Uttarakhand", "uttarakhand"),
    6: ("HR", "Haryana", "haryana"), 7: ("DL", "Delhi", "delhi"), 8: ("RJ", "Rajasthan", "rajasthan"),
    9: ("UP", "Uttar Pradesh", "uttar pradesh"), 10: ("BR", "Bihar", "bihar"), 11: ("SK", "Sikkim", "sikkim"),
    12: ("AR", "Arunachal Pradesh", "arunachal pradesh"), 13: ("NL", "Nagaland", "nagaland"),
    14: ("MN", "Manipur", "manipur"), 15: ("MZ", "Mizoram", "mizoram"), 16: ("TR", "Tripura", "tripura"),
    17: ("ML", "Meghalaya", "meghalaya"), 18: ("AS", "Assam", "assam"), 19: ("WB", "West Bengal", "west bengal"),
    20: ("JH", "Jharkhand", "jharkhand"), 21: ("OD", "Odisha", "odisha"), 22: ("CG", "Chhattisgarh", "chhattisgarh"),
    23: ("MP", "Madhya Pradesh", "madhya pradesh"), 24: ("GJ", "Gujarat", "gujarat"),
    27: ("MH", "Maharashtra", "maharashtra"), 28: ("AP", "Andhra Pradesh", "andhra pradesh"),
    29: ("KA", "Karnataka", "karnataka"), 30: ("GA", "Goa", "goa"), 31: ("LD", "Lakshadweep", "lakshadweep"),
    32: ("KL", "Kerala", "kerala"), 33: ("TN", "Tamil Nadu", "tamil nadu"), 34: ("PY", "Puducherry", "puducherry"),
    35: ("AN", "Andaman and Nicobar Islands", "andaman & nicobar islands"), 36: ("TS", "Telangana", "telangana"),
    37: ("LA", "Ladakh", "ladakh"),
    38: ("DN", "Dadra and Nagar Haveli and Daman and Diu", "dadra & nagar haveli and daman & diu"),
}

t0 = time.time()
def log(m): print(f"[{time.time()-t0:7.1f}s] {m}", flush=True)

def connect(dbname):
    path = os.path.join(TMP, dbname)
    for p in (path, path + ".wal"):
        if os.path.exists(p):
            os.remove(p)
    c = duckdb.connect(path)
    c.execute("SET memory_limit='2GB'; SET threads=2; SET preserve_insertion_order=false;")
    c.execute(f"SET temp_directory='{os.path.join(TMP, dbname + '.spill')}'")
    c.execute("LOAD spatial;")
    return c, path

def dump(obj, name):
    with open(os.path.join(OUT, name), "w") as f:
        json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))

P = lambda f: os.path.join(RAW, f + ".parquet")

# =====================================================================================
if MODE == "map":
    c, dbp = connect("map.duckdb")
    # every 10th habitation per PMGSY state, point in Lok Sabha constituency polygon (all 36 States/UTs drawn)
    c.execute(f"""create table pc as select CASE WHEN upper(pc_name)='LADAKH' THEN 37 ELSE State_LGD END st, ST_MakeValid(geometry::GEOMETRY) g from '{P('parliament')}'""")
    c.execute(f"""create table h as select STATE_ID sid, geometry::GEOMETRY g from
        (select *, row_number() over (partition by STATE_ID order by HAB_ID) rn from '{P('habitations')}') where rn % 10 = 1""")
    rows = c.execute("""select h.sid, pc.st, count(*) n from h join pc on ST_Within(h.g, pc.g) group by all""").fetchall()
    tot = dict(c.execute("select sid, count(*) from h group by 1").fetchall())
    nhab = dict(c.execute(f"select STATE_ID, count(*) from '{P('habitations')}' group by 1").fetchall())
    nrd = dict(c.execute(f"select STATE_ID, count(*) from '{P('roads')}' group by 1").fetchall())
    best = {}
    for sid, st, n in rows:
        if sid not in best or n > best[sid][1]:
            best[sid] = (st, n)
    mapping = []
    for sid in sorted(tot):
        st, n = best.get(sid, (None, 0))
        mapping.append(dict(pmgsy_state_id=sid, st=st, st_name=STATES.get(st, ("", ""))[1] if st else None,
                            sample_points=tot[sid], share_in_state=round(n / tot[sid], 4),
                            habitations=nhab.get(sid, 0), road_pieces=nrd.get(sid, 0)))
    by_st = {}
    for m in mapping:
        by_st.setdefault(m["st"], []).append(m["pmgsy_state_id"])
    dump(dict(meta=dict(
        title="PMGSY (GeoSadak/OMMS) STATE_ID to LGD state code",
        method="Every 10th PMGSY habitation (ordered by HAB_ID) of each STATE_ID placed by point in polygon against lgd_parliament polygons; the LGD state holding most sample points is the match. The parliament layer files PC Ladakh under Jammu and Kashmir (pre-2019); it is counted as Ladakh (37). share_in_state is that state's share of the sample (the rest are border or offshore points).",
        built=BUILT, no_pmgsy_layer=[STATES[s][1] for s in STATES if s not in by_st]),
        mapping=mapping, by_lgd_state={str(k): v for k, v in by_st.items()}), "pmgsy_state_map.json")
    for m in mapping:
        print(m)
    c.close(); os.remove(dbp)
    sys.exit(0)

# =====================================================================================
if MODE == "mgnrega":
    c, dbp = connect("mg.duckdb")
    mcols = ["dist_lgd", "dtname", "state_lgd", "stname", "fin_year", "month", "Total_Exp", "Wages",
             "Material_and_skilled_Wages", "Total_Adm_Expenditure", "Persondays_of_Central_Liability_so_far",
             "Women_Persondays", "SC_persondays", "ST_persondays", "Total_Households_Worked",
             "Total_Individuals_Worked", "Total_No_of_HHs_completed_100_Days_of_Wage_Employment",
             "Average_days_of_employment_provided_per_Household", "Average_Wage_rate_per_day_per_person",
             "percentage_payments_gererated_within_15_days", "Number_of_GPs_with_NIL_exp",
             "Total_No_of_Active_Job_Cards"]
    # financial year runs April..March; latest = highest fin_year, then latest month in that FY
    mon = "CASE lower(substr(month,1,3)) " + " ".join(
        f"WHEN '{m}' THEN {i}" for i, m in enumerate(
            ["apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec", "jan", "feb", "mar"], 1)) + " ELSE 0 END"
    c.execute(f"""create table m as select *, {mon} mo, count(*) over (partition by dist_lgd) nsnap
        from '{P('mgnrega')}'""")
    c.execute(f"""create table latest as select * from m qualify row_number() over
        (partition by dist_lgd order by coalesce(fin_year,'') desc, mo desc, coalesce(Total_Exp,-1) desc) = 1""")
    rows = c.execute(f"select {', '.join(mcols)}, nsnap from latest order by state_lgd, dtname").fetchall()
    dups = c.execute("select state_lgd, dtname, nsnap from latest where nsnap>1 order by 1,2").fetchall()
    nodata = c.execute("select state_lgd, dtname from latest where fin_year is null order by 1,2").fetchall()
    rnd = lambda v: round(v, 2) if isinstance(v, float) else v
    by_state = {}
    for r in rows:
        s = by_state.setdefault(r[2], dict(districts=0, with_data=0, total_exp_lakh=0.0, persondays=0.0))
        s["districts"] += 1
        if r[4] is not None:
            s["with_data"] += 1
        s["total_exp_lakh"] += r[6] or 0
        s["persondays"] += r[10] or 0
    for s in by_state.values():
        s["total_exp_lakh"] = round(s["total_exp_lakh"], 1); s["persondays"] = round(s["persondays"])
    dump(dict(meta=dict(
        title="MGNREGA by district, all States and UTs, latest snapshot per district",
        built=BUILT, fields=mcols + ["snapshots_in_source"],
        units="Total_Exp, Wages, Material_and_skilled_Wages, Total_Adm_Expenditure in Rs lakh; persondays in days; Average_Wage_rate in Rs per day",
        note="One row per dist_lgd: the latest cumulative snapshot as published (highest fin_year, then latest month of the April to March year). snapshots_in_source counts the rows the source holds for that district. Rows with null fin_year and month carry no MGNREGA figures in the source. Persondays = Persondays_of_Central_Liability_so_far. percentage_payments_gererated_within_15_days exceeds 100 for some districts as published.",
        join="dist_lgd = LGD district code (the dt key); state_lgd = st",
        source=dict(layer="mgnrega_districts", via="bharatlas (urbanmorph/geodata)", url="https://data.bharatlas.com/economy/mgnrega-districts/MGNREGA_Districts_2025_26.parquet",
                    origin="District-wise MGNREGA Data at a Glance, Ministry of Rural Development, data.gov.in", licence="GODL-India"),
        districts=len(rows), districts_with_multiple_snapshots=[list(d) for d in dups],
        districts_without_figures=[list(d) for d in nodata],
        by_state={str(k): v for k, v in sorted(by_state.items())}),
        rows=[[rnd(v) for v in r] for r in rows]), "mgnrega.json")
    print(len(rows), "districts;", len(dups), "with multiple snapshots;", len(nodata), "without figures")
    c.close(); os.remove(dbp)
    sys.exit(0)

# =====================================================================================
assert MODE == "state"
ST = int(sys.argv[4])
AB, ST_NAME, SAGY_NAME = STATES[ST]
c, dbp = connect(f"st{ST}.duckdb")
def one(s): return c.execute(s).fetchone()

pm = json.load(open(os.path.join(OUT, "pmgsy_state_map.json")))
PM_IDS = pm["by_lgd_state"].get(str(ST), [])
PM_LIST = ",".join(map(str, PM_IDS)) if PM_IDS else "-1"

# ---------- GP polygons (dissolve village-level pieces by gpcode) ----------
c.execute(f"""
create table piece as
select gpcode, coalesce(nullif(trim(lgd_name),''), trim(gpname)) nm, lgd_status,
       coalesce(o.dtname_now, (select any_value(q.dtname_now) from '{P('panchayats')}' q
                where q.st_lgd={ST} and q.dist_lgd_now=o.dt_lgd), o.dtname) dist,
       coalesce(dist_lgd_now, dt_lgd) dist_lgd,
       coalesce(nullif(trim(blkname),''), nullif(trim(block_name),''), nullif(trim(b_pan_name),'')) blk,
       xmin, ymin, xmax, ymax, ST_MakeValid(geometry::GEOMETRY) g
from '{P('panchayats')}' o where o.st_lgd={ST} and o.gpcode<>''
""")
npieces = one("select count(*) from piece")[0]
nocode = one(f"select count(*) from '{P('panchayats')}' where st_lgd={ST} and (gpcode='' or gpcode is null)")[0]
if npieces == 0:
    c.close(); os.remove(dbp)
    res = dict(st=ST, ab=AB, st_name=ST_NAME, gps=0, pieces_without_gp_code=nocode, status="no_gp_polygons")
    json.dump(res, open(os.path.join(TMP, f"val_{AB}.json"), "w"))
    log(f"{AB}: no GP polygons in source ({nocode} pieces without GP code)")
    sys.exit(0)
BX = one("select min(xmin), min(ymin), max(xmax), max(ymax) from piece")
c.execute("""
create table gp as
with b as (select gpcode, blk, count(*) n, sum(ST_Area(g)) a from piece where blk is not null group by all),
     bm as (select gpcode, blk, count(*) over (partition by gpcode) nblk from b
            qualify row_number() over (partition by gpcode order by n desc, a desc, blk) = 1)
select p.gpcode::int lgd, any_value(nm) nm, any_value(lgd_status) status,
       mode(dist) dist, mode(dist_lgd) dist_lgd, any_value(bm.blk) blk, any_value(bm.nblk) nblk,
       ST_MakeValid(ST_Union_Agg(g)) g
from piece p left join bm using (gpcode) group by p.gpcode
""")
c.execute("drop table piece")
c.execute("alter table gp add column cen GEOMETRY")
c.execute("update gp set cen = ST_Centroid(g)")
for col in ("bx0", "by0", "bx1", "by1"):
    c.execute(f"alter table gp add column {col} DOUBLE")
c.execute("update gp set bx0=ST_XMin(g), by0=ST_YMin(g), bx1=ST_XMax(g), by1=ST_YMax(g)")
NGP = one("select count(*) from gp")[0]
lon_c = one("select avg(ST_X(cen)) from gp")[0]
ZONE = int((lon_c + 180) // 6) + 1
UTM = f"EPSG:326{ZONE}"
DISTS = [r[0] for r in c.execute("select distinct dist_lgd from gp order by 1").fetchall()]
log(f"{AB}: GPs {NGP}, districts {len(DISTS)}, UTM zone {ZONE}, PMGSY ids {PM_IDS}")

# ---------- villages per GP (LGD code join) ----------
c.execute(f"create table vil as select vil_lgd, gp_code from '{P('villages')}' where state_lgd={ST}")
c.execute("create table gpv as select gp_code lgd, count(*) nv from vil where gp_code>0 group by 1")
c.execute(f"create table othervil as select vil_lgd from '{P('villages')}' where state_lgd<>{ST}")

# ---------- JJM facilities: village LGD code -> GP; spatial fallback ----------
c.execute(f"""
create table jjm as
select try_cast(vill_lgd_code as int) vcode, fac_cat, fac_class, geometry::GEOMETRY g
from '{P('jjm')}'
where try_cast(vill_lgd_code as int) in (select vil_lgd from vil)
   or (xmin between {BX[0]} and {BX[2]} and ymin between {BX[1]} and {BX[3]})
""")
c.execute("create table jjm_code as select j.vcode, j.fac_cat, j.fac_class, v.gp_code lgd from jjm j join vil v on j.vcode=v.vil_lgd where v.gp_code>0")
c.execute("""
create table jjm_fb_cand as
select j.* from jjm j
where not exists (select 1 from vil v where v.vil_lgd=j.vcode and v.gp_code>0)
  and not exists (select 1 from othervil a where a.vil_lgd=j.vcode)
""")
c.execute("drop table jjm; drop table othervil")
c.execute("create table jjm_fb (fac_cat VARCHAR, fac_class VARCHAR, lgd INT)")
for d in DISTS:
    c.execute(f"""insert into jjm_fb select f.fac_cat, f.fac_class, gp.lgd from jjm_fb_cand f
        join (select lgd, g from gp where dist_lgd={d}) gp on ST_Within(f.g, gp.g)""")
c.execute("""
create table jjm_gp as
with a as (select lgd, fac_cat, fac_class from jjm_code union all select lgd, fac_cat, fac_class from jjm_fb)
select lgd, count(*) tot,
  sum((fac_cat='water_source' and fac_class='Ground Water')::int) gw,
  sum((fac_cat='water_source' and fac_class='Surface Water')::int) sw,
  sum((fac_cat='water_source' and fac_class not in ('Ground Water','Surface Water'))::int) ow,
  sum((fac_cat<>'water_source' and fac_class='Balwadi/Aganwadi')::int) awc,
  sum((fac_cat<>'water_source' and fac_class<>'Balwadi/Aganwadi')::int) sch
from a group by 1
""")
jjm_stats = dict(points_by_code=one("select count(*) from jjm_code")[0],
                 fallback_candidates=one("select count(*) from jjm_fb_cand")[0],
                 points_by_spatial_fallback=one("select count(*) from jjm_fb")[0])
c.execute("drop table jjm_code; drop table jjm_fb_cand; drop table jjm_fb")
log(f"JJM {jjm_stats}")

# ---------- PMGSY habitations: point in GP polygon ----------
c.execute(f"""create table hab as select HAB_ID, TOT_POPULA pop, xmin x, ymin y, geometry::GEOMETRY g
from '{P('habitations')}' where STATE_ID in ({PM_LIST})""")
c.execute("create table hab_hit (lgd INT, pop INT)")
for d in DISTS:
    c.execute(f"""insert into hab_hit select gp.lgd, h.pop from
        (select * from gp where dist_lgd={d}) gp
        join hab h on h.x between gp.bx0 and gp.bx1 and h.y between gp.by0 and gp.by1 and ST_Within(h.g, gp.g)""")
c.execute("create table hab_gp as select lgd, count(*) n, sum(pop) pop from hab_hit group by 1")
hab_stats = dict(habitations=one("select count(*) from hab")[0], assigned=one("select count(*) from hab_hit")[0])
c.execute("drop table hab; drop table hab_hit")
log(f"HAB {hab_stats}")

# ---------- PMGSY / DRRP roads: clip lines to GP polygons, length in the state's UTM zone ----------
c.execute(f"""create table rd as select ER_ID, RoadCatego cat, RoadOwner own, xmin, ymin, xmax, ymax, geometry::GEOMETRY g
from '{P('roads')}' where STATE_ID in ({PM_LIST})""")
c.execute("create table rd_gp (lgd INT, ER_ID INT, cat VARCHAR, own VARCHAR, m DOUBLE)")
for d in DISTS:
    c.execute(f"""insert into rd_gp select gp.lgd, r.ER_ID, r.cat, r.own,
        ST_Length(ST_Transform(ST_Intersection(r.g, gp.g), 'EPSG:4326', '{UTM}', always_xy := true)) m
        from (select * from gp where dist_lgd={d}) gp
        join rd r on r.xmax >= gp.bx0 and r.xmin <= gp.bx1 and r.ymax >= gp.by0 and r.ymin <= gp.by1
                 and ST_Intersects(r.g, gp.g)""")
    c.execute("checkpoint")
c.execute("create table rd_sum as select lgd, count(distinct ER_ID) filter (where m>=1) n, sum(m)/1000.0 km from rd_gp group by 1")
rd_total_km = one(f"select sum(ST_Length(ST_Transform(g,'EPSG:4326','{UTM}', always_xy := true)))/1000 from rd")[0]
rd_stats = dict(line_pieces=one("select count(*) from rd")[0],
                roads_distinct_er_id=one("select count(distinct ER_ID) from rd")[0],
                total_km=round(rd_total_km or 0, 1),
                roads_with_1m_inside_a_gp=one("select count(distinct ER_ID) from rd_gp where m>=1")[0],
                km_inside_gps=round(one("select coalesce(sum(km),0) from rd_sum")[0], 1),
                line_pieces_by_category=dict(c.execute("select coalesce(cat,'NA'), count(*) from rd group by 1 order by 2 desc").fetchall()),
                line_pieces_by_owner=dict(c.execute("select coalesce(own,'NA'), count(*) from rd group by 1 order by 2 desc").fetchall()))
c.execute("drop table rd")
road_obj = {}
for l, o, k in c.execute("select lgd, own, sum(m)/1000 from rd_gp group by 1,2").fetchall():
    road_obj.setdefault(l, {"o": {}, "c": {}})["o"][o or "NA"] = round(k, 2)
for l, o, k in c.execute("select lgd, cat, sum(m)/1000 from rd_gp group by 1,2").fetchall():
    road_obj.setdefault(l, {"o": {}, "c": {}})["c"][o or "NA"] = round(k, 2)
for l, p, n in c.execute("select lgd, pop, n from hab_gp").fetchall():
    road_obj.setdefault(l, {"o": {}, "c": {}})["p"] = int(p or 0)
c.execute("drop table rd_gp")
log(f"ROADS {dict((k, v) for k, v in rd_stats.items() if not k.startswith('line_pieces_by'))}")

# ---------- SAGY: LGD code in drawn_as ----------
c.execute(f"""
create table sagy as select panchayat, district, block, households, house_connections, why_unmapped, lower(state) stl,
  try_cast(regexp_extract(drawn_as, 'LGD ([0-9]+)', 1) as int) lgd
from '{P('sagy')}' where lower(state)='{SAGY_NAME}' or try_cast(regexp_extract(drawn_as, 'LGD ([0-9]+)', 1) as int) in (select lgd from gp)
""")
sagy_rows = c.execute("select lgd, panchayat, district, block, households, house_connections, why_unmapped, stl from sagy").fetchall()

# ---------- Assembly and parliament by GP centroid ----------
# The assembly layer files a few slivers under a neighbouring State_LGD, and keeps undivided Andhra Pradesh
# numbering. Rules: keep rows whose st_code is the majority code of their State_LGD; a minority-code row
# belongs to the state whose LGD code equals its st_code. Andhra Pradesh (28): old 120..294 -> 1..175;
# old 1..119 filed under 28 are Telangana.
c.execute(f"""create table acall as select State_LGD sl, st_code sc, ac_no, ac_name, ST_MakeValid(geometry::GEOMETRY) g
  from '{P('assembly')}' where ac_no>0""")
c.execute("""create table maj as select sl, arg_max(sc, n) msc from (select sl, sc, count(*) n from acall group by all) group by 1""")
if ST == 28:
    acsel = "select ac_no-119 ac_no, ac_name, g from acall where sl=28 and sc='28' and ac_no between 120 and 294"
elif ST == 36:
    acsel = "select ac_no, ac_name, g from acall where sl=36 or (sl=28 and sc='28' and ac_no<=119)"
else:
    acsel = f"""select ac_no, ac_name, g from acall a join maj using (sl)
        where (a.sl={ST} and a.sc=maj.msc) or (a.sc<>maj.msc and try_cast(a.sc as int)={ST})"""
c.execute(f"create table ac as {acsel}")
c.execute("drop table acall")
pc_off = 17 if ST == 28 else 0
c.execute(f"""create table pc as select pc_no-{pc_off} pc_no, pc_name, ST_MakeValid(geometry::GEOMETRY) g
  from '{P('parliament')}' where State_LGD={ST}""")
if ST == 38:  # both UT seats are numbered 1 in the layer; ECI numbers Daman and Diu as 2
    c.execute("update pc set pc_no=2 where upper(pc_name) like 'DAMAN%'")
n_ac_layer = one("select count(distinct ac_no) from ac")[0]
n_pc_layer = one("select count(distinct pc_no) from pc")[0]
c.execute("""create table gp_ac as select gp.lgd, arg_min(ac.ac_no, ac.ac_no) ac_no, arg_min(ac.ac_name, ac.ac_no) ac_name,
  count(*) nhit from gp join ac on ST_Within(gp.cen, ac.g) group by 1""")
c.execute("""create table gp_pc as select gp.lgd, arg_min(pc.pc_no, pc.pc_no) pc_no, arg_min(pc.pc_name, pc.pc_no) pc_name, count(*) nhit
  from gp join pc on ST_Within(gp.cen, pc.g) group by 1""")
miss_ac = [r[0] for r in c.execute("select lgd from gp where lgd not in (select lgd from gp_ac)").fetchall()]
miss_pc = [r[0] for r in c.execute("select lgd from gp where lgd not in (select lgd from gp_pc)").fetchall()]
if miss_ac and n_ac_layer:
    c.execute(f"""insert into gp_ac select lgd, arg_min(ac_no, d), arg_min(ac_name, d), 0 from
      (select gp.lgd, ac.ac_no, ac.ac_name, ST_Distance(gp.cen, ac.g) d from gp, ac
       where gp.lgd in ({','.join(map(str, miss_ac))})) group by lgd""")
if miss_pc and n_pc_layer:
    c.execute(f"""insert into gp_pc select lgd, arg_min(pc_no, d), arg_min(pc_name, d), 0 from
      (select gp.lgd, pc.pc_no, pc.pc_name, ST_Distance(gp.cen, pc.g) d from gp, pc
       where gp.lgd in ({','.join(map(str, miss_pc))})) group by lgd""")
log(f"AC layer {n_ac_layer}, PC layer {n_pc_layer}; nearest fallback AC {len(miss_ac)}, PC {len(miss_pc)}")

# Assam: polygons predate the 2023 delimitation, so the numbers do not match today's seats
AC_STALE = ST == 18

# ---------- assemble ----------
rows = c.execute("""
select gp.lgd, gp.nm, gp.dist, gp.blk, coalesce(gpv.nv,0),
  round(ST_Y(gp.cen),4), round(ST_X(gp.cen),4),
  coalesce(rd_sum.n,0), round(coalesce(rd_sum.km,0),2),
  coalesce(hab_gp.n,0),
  coalesce(jjm_gp.tot,0), jjm_gp.gw, jjm_gp.sw, jjm_gp.ow, jjm_gp.sch, jjm_gp.awc,
  gp_ac.ac_no, gp_ac.ac_name, gp_pc.pc_name, gp.status, gp.nblk, gp.dist_lgd, hab_gp.pop, gp_pc.pc_no
from gp left join gpv using (lgd) left join rd_sum using (lgd) left join hab_gp using (lgd)
left join jjm_gp using (lgd) left join gp_ac using (lgd) left join gp_pc using (lgd)
order by gp.dist, gp.blk, gp.nm
""").fetchall()
c.close()
for p in (dbp, dbp + ".wal"):
    if os.path.exists(p):
        os.remove(p)

gp_codes = {r[0] for r in rows}
sagy_by, sagy_unmatched, sagy_listed = {}, [], 0
for lgd, pan, dist, blk, hh, conn, why, stl in sagy_rows:
    if stl == SAGY_NAME:
        sagy_listed += 1
    if lgd in gp_codes:
        sagy_by[lgd] = dict(households=hh, house_connections=conn)
    elif stl == SAGY_NAME:
        sagy_unmatched.append(dict(panchayat=pan, district=dist, block=blk, lgd=lgd, why=why or "LGD code not among drawn GPs"))

def tc(s):
    if not s or not s.isupper():
        return s
    return re.sub(r"\((Sc|St)\)", lambda m: "(" + m.group(1).upper() + ")", s.title())

HAS_PMGSY = bool(PM_IDS)
gps = []
for r in rows:
    (lgd, nm, dist, blk, nv, lat, lon, rn, rkm, hn, jt, gw, sw, ow, sch, awc, acn, acname, pcname,
     status, nblk, dlgd, pop, pcn) = r
    parts = [(k, v) for k, v in (("GW", gw), ("SW", sw), ("OW", ow), ("SCH", sch), ("AWC", awc)) if v]
    brk = ";".join(f"{k}:{v}" for k, v in parts)
    ac_id = f"{AB}-{acn}" if acn is not None and not AC_STALE else None
    pc_id = f"{AB}-{pcn}" if pcn is not None and not AC_STALE else None
    ro = road_obj.get(lgd, {"o": {}, "c": {}})
    ro.setdefault("p", 0)
    gps.append([lgd, tc(nm), dist, tc(blk), nv, lat, lon,
                rn if HAS_PMGSY else None, rkm if HAS_PMGSY else None, hn if HAS_PMGSY else None, None,
                jt, brk, 1 if lgd in sagy_by else 0, ac_id, tc(acname), tc(pcname), pc_id, dlgd,
                ro if HAS_PMGSY else None])

def cov(i, test=lambda v: v not in (None, 0, "")):
    return sum(1 for g in gps if test(g[i]))

counts = dict(
    gps=len(gps), districts=len({g[18] for g in gps}), blocks=len({(g[18], g[3]) for g in gps}),
    gps_current_in_lgd=sum(1 for r in rows if r[19] == "current"),
    gps_not_in_current_lgd=sum(1 for r in rows if r[19] != "current"),
    pieces_without_gp_code=nocode,
    gps_with_villages=cov(4), villages_linked=sum(g[4] for g in gps),
    gps_with_roads=cov(7), gps_with_habitations=cov(9), gps_with_jjm=cov(11),
    sagy_gps=cov(13), sagy_listed=sagy_listed, sagy_unmatched=len(sagy_unmatched),
    gps_with_ac=sum(1 for r in rows if r[16] is not None), gps_with_pc=sum(1 for r in rows if r[23] is not None),
    ac_assigned_by_nearest=len(miss_ac), pc_assigned_by_nearest=len(miss_pc),
    distinct_ac=len({r[16] for r in rows if r[16] is not None}), distinct_pc=len({r[23] for r in rows if r[23] is not None}),
    ac_in_layer=n_ac_layer, pc_in_layer=n_pc_layer,
    gps_spanning_two_blocks=sum(1 for r in rows if (r[20] or 0) > 1),
    roads=rd_stats, habitations=hab_stats, jjm=jjm_stats,
)

notes = []
if not HAS_PMGSY:
    notes.append("No PMGSY GeoSadak roads or habitations for this State/UT in the source layer: pmgsy_roads, pmgsy_km, hab_total and roads are null (not zero).")
if AC_STALE:
    notes.append("Assembly and Lok Sabha polygons predate the 2023 Assam delimitation (e.g. AC 1 Ratabari, PC Kaliabor, PC Autonomous District). ac_name and pc_name show the old constituency containing the GP centroid; ac_id and pc_id are null because the old numbers do not match today's seats.")
if ST == 28:
    notes.append("The assembly layer keeps undivided Andhra Pradesh numbering (120 to 294) and Lok Sabha numbering (18 to 42); renumbered to today's 1 to 175 and 1 to 25 by subtracting 119 and 17. The 7 mandals moved from Telangana in 2014 sit in the old Bhadrachalam polygon (filed under Telangana here) and take the nearest Andhra Pradesh AC.")
if ST == 36:
    notes.append("Telangana AC polygons come from the assembly layer's Telangana rows plus old AC 119 Bhadrachalam filed under Andhra Pradesh.")
if ST == 38:
    notes.append("Both UT Lok Sabha seats carry pc_no 1 in the layer; pc_id uses ECI numbering DN-1 Dadra and Nagar Haveli, DN-2 Daman and Diu. ST_ABBR DN is used for the merged UT.")

meta = dict(
    title=f"{ST_NAME} gram panchayat accountability table",
    st=ST, st_name=ST_NAME, st_abbr=AB, built=BUILT,
    fields=["lgd", "name", "district", "block", "villages", "lat", "lon", "pmgsy_roads", "pmgsy_km",
            "hab_total", "hab_connected", "jjm_total", "jjm_breakdown", "sagy", "ac_id", "ac_name", "pc_name",
            "pc_id", "dt", "roads"],
    field_notes={
        "lgd": "Gram panchayat LGD code (gpcode in lgd_panchayats)",
        "name": "LGD current name where listed, else NIC Bharatmaps name",
        "district": "District LGD places the GP in today (dtname_now), else the 2023 map district",
        "block": "Block name (blkname, else block_name, else block panchayat name); for GPs drawn across two blocks, the block with most pieces (ties: larger area)",
        "villages": "Count of lgd_villages polygons whose gp_code equals the GP code",
        "lat/lon": "Centroid of the dissolved GP polygon, WGS84, 4 decimals",
        "pmgsy_roads": "Distinct GeoSadak road segments (ER_ID) with at least 1 m inside the GP polygon; a segment crossing GPs counts in each",
        "pmgsy_km": f"Km of GeoSadak road line inside the GP polygon (clipped, measured in UTM zone {ZONE}N). All DRRP categories, not only PMGSY-built roads",
        "hab_total": "PMGSY habitation points falling inside the GP polygon",
        "hab_connected": "Always null: the habitations layer has no connectivity field",
        "jjm_total": "JJM facility points linked to the GP",
        "jjm_breakdown": "GW ground-water source; SW surface-water source; OW other water source (rain, traditional, others); SCH school; AWC anganwadi. Zero counts omitted, ';' separated",
        "sagy": "1 if the GP is on the SAGY list (JJM priority-areas report, marked 29 Nov 2023), else 0. No adoption year in source",
        "ac_id": "\"<ST>-<AC no>\" of the assembly constituency containing the GP centroid (ECI numbering)",
        "ac_name": "Assembly constituency name as the polygon layer spells it",
        "pc_name": "Lok Sabha constituency containing the GP centroid",
        "pc_id": "\"<ST>-<PC no>\"",
        "dt": "District LGD code (dist_lgd_now, else the 2023 map code); join key to mgnrega.json",
        "roads": "{o:{owner:km}, c:{category:km}, p:population of PMGSY habitations inside the GP}; km clipped to the GP polygon; null where the State/UT has no PMGSY layer",
    },
    notes=notes,
    pmgsy_state_ids=PM_IDS, utm_zone=ZONE,
    district_lgd={d: l for d, l in sorted({(r[2], r[21]) for r in rows})},
    sagy_detail={str(k): v for k, v in sagy_by.items()},
    sagy_unmatched=sagy_unmatched,
    counts=counts,
    sources=[
        dict(layer="lgd_panchayats", via="bharatlas (urbanmorph/geodata)", origin="Local Government Directory (LGD); boundaries from NIC Bharatmaps (December 2023); compiled by ramSeraph/indian_admin_boundaries", licence="CC0-1.0"),
        dict(layer="lgd_villages", via="bharatlas", origin="LGD; boundaries from NIC Bharatmaps; compiled by ramSeraph/indian_admin_boundaries", licence="CC0-1.0"),
        dict(layer="pmgsy_roads", via="bharatlas", origin="PMGSY GeoSadak / OMMS, Ministry of Rural Development; compiled by ramSeraph/indianopenmaps (DataMeet community)", licence="GODL-India"),
        dict(layer="pmgsy_habitations", via="bharatlas", origin="PMGSY GeoSadak / OMMS, Ministry of Rural Development; compiled by ramSeraph/indianopenmaps (updated 20 Oct 2024)", licence="GODL-India"),
        dict(layer="jjm_facilities", via="bharatlas", origin="Jal Jeevan Mission, Ministry of Jal Shakti; compiled by ramSeraph/indianopenmaps", licence="CC0-1.0 from the compiler; publisher states no open licence"),
        dict(layer="sagy_panchayats", via="bharatlas", origin="Ministry of Rural Development SAGY list, via the JJM priority-areas report (ejalshakti.gov.in)", licence="CC0-1.0"),
        dict(layer="lgd_assembly", via="bharatlas", origin="Local Government Directory; compiled by yashveeeeeeer/india-geodata", licence="CC0-1.0"),
        dict(layer="lgd_parliament", via="bharatlas", origin="Local Government Directory; compiled by yashveeeeeeer/india-geodata", licence="CC0-1.0"),
    ],
    status="official", source="https://raw.githubusercontent.com/urbanmorph/geodata/HEAD/catalog.json", as_of=BUILT,
    credit="Data via bharatlas (bharatlas.com, urbanmorph/geodata). Original sources and licences as listed.",
)
dump(dict(meta=meta, gps=gps), f"gp_{AB}.json")
val = dict(st=ST, ab=AB, st_name=ST_NAME, status="ok", pmgsy=PM_IDS, utm=ZONE, secs=round(time.time() - t0),
           size_kb=round(os.path.getsize(os.path.join(OUT, f"gp_{AB}.json")) / 1024), **{k: v for k, v in counts.items() if not isinstance(v, dict)},
           roads_km_inside=rd_stats["km_inside_gps"], roads_total_km=rd_stats["total_km"],
           hab_total=hab_stats["habitations"], hab_assigned=hab_stats["assigned"],
           jjm_code=jjm_stats["points_by_code"], jjm_spatial=jjm_stats["points_by_spatial_fallback"],
           ac_stale=AC_STALE)
json.dump(val, open(os.path.join(TMP, f"val_{AB}.json"), "w"))
log(f"done {AB}: {json.dumps(val)}")
