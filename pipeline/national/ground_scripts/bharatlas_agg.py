# Aggregate selected bharatlas layers to LGD districts (and later GPs / wards).
# Run with python3 (not -I, needs duckdb); reads parquet only (no code from downloads).
import duckdb, json, sys, os, time
BL = sys.argv[1]          # dl/bharatlas dir
DB = sys.argv[2]          # duckdb file
c = duckdb.connect(DB)
c.execute("LOAD spatial; SET memory_limit='2GB'; SET threads=4; SET preserve_insertion_order=false")
P = lambda n: f"'{os.path.join(BL, n + '.parquet')}'"
G = lambda col: f"ST_GeomFromWKB(ST_AsWKB({col}))"   # drop CRS tag (all are lon/lat WGS84)
t0 = time.time()
def log(*a): print(f"[{time.time()-t0:6.0f}s]", *a, flush=True)

c.execute(f"""create or replace table dist as
  select dist_lgd dt, any_value(state_lgd) st, any_value(dtname) dn, {G('ST_MakeValid(ST_Union_Agg(geometry))')} g
  from {P('lgd_districts')} where dist_lgd > 0 group by 1""")
log("districts", c.execute("select count(*) from dist").fetchone())

# ---- point layers -> pts(layer, sub, flag, g)
parts = [
 # health facilities (NIN register)
 f"""select 'health' layer, case facility_type
       when 'SubCentre' then 'sc' when 'Primary Health Centre' then 'phc' when 'Community Health Center' then 'chc'
       when 'Urban Health Centre' then 'uhc' when 'Urban Health Posts' then 'uhc' when 'Dispensaries' then 'other' when 'Ayush Dispensaries' then 'other'
       when 'Others' then 'other' else 'hosp' end sub, null::varchar flag, {G('geometry')} g from {P('nin_health_facilities')}""",
 f"""select 'nhp_hospital', null, null, {G('geometry')} from {P('nhp_hospitals')} where location_check in ('ok','city_centre')""",
 f"""select 'school', case when sch_mgmt in ('Department of Education','Local Body','Tribal Welfare Department','Social Welfare Department','Other Govt. managed schools','Ministry of Labour','Kendriya Vidyalaya / Central School','Jawahar Navodaya Vidyalaya','Sainik School','Railway School','Central Tibetan School','Central Govt','Government Aided') then 'govt' when sch_mgmt is null then 'unknown' else 'private' end,
       concat_ws(',', case when drink='No' then 'no_water' end, case when elec like 'No%' or elec like '%Not Functional' then 'no_power' end, case when toilet_yn='No' then 'no_toilet' end),
       {G('geometry')} from {P('udise_schools')}""",
 f"""select 'jjm', case when fac_class='Balwadi/Aganwadi' then 'awc' when fac_cat='water_source' then 'water_source' else 'school' end, null, {G('geometry')} from {P('jjm_facilities')}""",
 f"""select 'amrit_sarovar', null, null, {G('geometry')} from {P('amrit_sarovar_ponds')}""",
 f"""select 'landslide', null, null, {G('geometry')} from {P('gsi_landslide_inventory')}""",
 f"""select 'rail_station', null, null, {G('geometry')} from {P('ir_stations')}""",
 f"""select 'metro_station', null, null, {G('geometry')} from {P('urban_rail_stations')}""",
 f"""select 'smart_city', city, null, {G('geometry')} from {P('smart_cities')} where mapped""",
 f"""select 'sagy_gp', panchayat, null, {G('ST_PointOnSurface(geometry)')} from {P('sagy_panchayats')} where mapped and geometry is not null""",
 f"""select 'sbm_ulb', ulbnm, ulbcode, {G('ST_PointOnSurface(geometry)')} from {P('sbm_ulbs')} where geometry is not null""",
 f"""select 'gw_unit', class, null, {G('ST_PointOnSurface(geometry)')} from {P('cgwb_gw_extraction')} where geometry is not null""",
 f"""select 'police_station', police_station_name, 'AP', {G('ST_PointOnSurface(geometry)')} from {P('police_stations_ap')} where geometry is not null""",
 f"""select 'police_station', PS_NAME, 'BR', {G('ST_PointOnSurface(geometry)')} from {P('police_stations_bihar')} where geometry is not null""",
 f"""select 'police_station', POL_STN_NM, 'DL', {G('ST_PointOnSurface(geometry)')} from {P('police_stations_delhi')} where geometry is not null""",
 f"""select 'police_station', police_station_name, 'TN', {G('ST_PointOnSurface(geometry)')} from {P('police_stations_tn')} where geometry is not null""",
 f"""select 'police_station', PS_Name, 'TS', {G('ST_PointOnSurface(geometry)')} from {P('police_stations_telangana')} where geometry is not null""",
 f"""select 'aspirational', district, null, {G('ST_PointOnSurface(geometry)')} from {P('aspirational_districts')} where mapped and geometry is not null""",
 f"""select 'lwe', category, null, {G('ST_PointOnSurface(geometry)')} from {P('lwe_districts')} where mapped and geometry is not null""",
 f"""select 'landslide_rank', rank::varchar, null, {G('ST_PointOnSurface(geometry)')} from {P('landslide_districts')} where mapped and geometry is not null""",
 f"""select 'pesa_village', in_pesa_list::varchar, null, {G('ST_PointOnSurface(geometry)')} from {P('scheduled_areas_fifth')} where mapped and feature='village' and geometry is not null""",
 f"""select 'sixth_schedule', council, null, {G('ST_PointOnSurface(geometry)')} from {P('scheduled_areas_sixth')} where mapped and geometry is not null""",
]
if '--skip-pts' not in sys.argv:
    c.execute("create or replace table pts as " + " union all ".join(parts))
    log("pts", c.execute("select layer, count(*) from pts group by 1 order by 1").fetchall())
    c.execute("create or replace table ptsd as select p.*, d.dt from pts p join dist d on ST_Intersects(d.g, p.g)")
    log("ptsd", c.execute("select count(*) from ptsd").fetchone())

# ---- polygon layers
c.execute(f"""create or replace table seis as select case seismic_zo when 'Seismic Zone-V' then 5 when 'Seismic Zone-IV' then 4 when 'Seismic Zone-III' then 3 when 'Seismic Zone-II' then 2 end z, {G('ST_MakeValid(geom)')} g from {P('seismic_zones')} where seismic_zo is not null""")
c.execute(f"""create or replace table flood as select FID fid, {G('ST_MakeValid(geom)')} g from {P('india_flood_inventory')} where geom is not null""")
c.execute(f"""create or replace table pa as select coalesce(pa_name, name) name, category, {G('ST_MakeValid(geometry)')} g from {P('gs_wildlife')} where geometry is not null""")
c.execute(f"""create or replace table police_poly as
  select police_station_name ps, d_name dist, 'AP' st, {G('ST_MakeValid(geometry)')} g from {P('police_stations_ap')} union all
  select PS_NAME, DIST_NAME, 'BR', {G('ST_MakeValid(geometry)')} from {P('police_stations_bihar')} union all
  select POL_STN_NM, DIST_NM, 'DL', {G('ST_MakeValid(geometry)')} from {P('police_stations_delhi')} union all
  select police_station_name, district_name, 'TN', {G('ST_MakeValid(geometry)')} from {P('police_stations_tn')} union all
  select PS_Name, TS_PS_Dist, 'TS', {G('ST_MakeValid(geometry)')} from {P('police_stations_telangana')}""")
log("polys")
seis = dict(c.execute("select d.dt, max(s.z) from dist d join seis s on ST_Intersects(d.g, s.g) group by 1").fetchall()); log("seis", len(seis))
flood = dict(c.execute("select d.dt, count(distinct f.fid) from dist d join flood f on ST_Intersects(d.g, f.g) group by 1").fetchall()); log("flood", len(flood))
pa = {}
for dt, name, cat in c.execute("select d.dt, p.name, p.category from dist d join pa p on ST_Intersects(d.g, p.g)").fetchall():
    pa.setdefault(dt, []).append([name, cat])
log("pa", len(pa))

# ---- assemble district_ground
out = {}
dists = c.execute("select dt, st, dn from dist").fetchall()
for dt, st, dn in dists:
    out[dt] = {"dt_name": dn, "st": st}
def add(dt, k, v):
    if dt in out and v not in (None, 0, [], ""): out[dt][k] = v
for dt, layer, sub, n in c.execute("select dt, layer, sub, count(*) from ptsd where layer in ('health','school','jjm','gw_unit') group by all").fetchall():
    key = {"health": "health_", "school": "schools_", "jjm": "jjm_", "gw_unit": "gw_units_"}[layer] + (sub or "na").lower().replace(" ", "_").replace("-", "_")
    add(dt, key, n)
for dt, n, nw, np_, nt in c.execute("""select dt, count(*), count(*) filter (where flag like '%no_water%'), count(*) filter (where flag like '%no_power%'), count(*) filter (where flag like '%no_toilet%') from ptsd where layer='school' group by 1""").fetchall():
    add(dt, "schools_total", n); add(dt, "schools_no_drinking_water", nw); add(dt, "schools_no_power", np_); add(dt, "schools_no_toilet", nt)
for dt, n in c.execute("select dt, count(*) from ptsd where layer='health' group by 1").fetchall(): add(dt, "health_total", n)
for layer in ("nhp_hospital", "amrit_sarovar", "landslide", "rail_station", "metro_station", "sagy_gp", "sbm_ulb", "police_station", "pesa_village"):
    key = {"landslide": "landslides_recorded", "sagy_gp": "sagy_gps", "sbm_ulb": "ulbs_sbm", "police_station": "police_stations", "pesa_village": "fifth_schedule_villages", "nhp_hospital": "nhp_hospitals", "amrit_sarovar": "amrit_sarovars", "rail_station": "rail_stations", "metro_station": "metro_stations"}[layer]
    for dt, n in c.execute(f"select dt, count(*) from ptsd where layer='{layer}' group by 1").fetchall(): add(dt, key, n)
for dt, names in c.execute("select dt, list(distinct sub) from ptsd where layer='smart_city' group by 1").fetchall(): add(dt, "smart_cities", sorted(names))
for dt, v in c.execute("select dt, min(sub) from ptsd where layer='aspirational' group by 1").fetchall(): add(dt, "aspirational", True)
for dt, v in c.execute("select dt, any_value(sub) from ptsd where layer='lwe' group by 1").fetchall(): add(dt, "lwe", v)
for dt, v in c.execute("select dt, min(sub::int) from ptsd where layer='landslide_rank' group by 1").fetchall(): add(dt, "landslide_exposure_rank", v)
for dt, v in c.execute("select dt, list(distinct sub) from ptsd where layer='sixth_schedule' group by 1").fetchall(): add(dt, "sixth_schedule_councils", sorted(x for x in v if x))
for dt in out:
    add(dt, "seismic_zone", seis.get(dt)); add(dt, "flood_events_1967_2020", flood.get(dt))
    if dt in pa:
        add(dt, "protected_areas", len(pa[dt])); out[dt]["protected_area_names"] = sorted({n for n, _ in pa[dt]})[:12]
    g = out[dt]
    tot = sum(v for k, v in g.items() if k.startswith("gw_units_") and k != "gw_units_not_assessed")
    bad = g.get("gw_units_over_exploited", 0) + g.get("gw_units_critical", 0)
    if tot: g["gw_stressed_share"] = round(bad / tot, 3)
json.dump({str(k): v for k, v in out.items()}, open(os.path.join(os.path.dirname(DB), "district_ground_raw.json"), "w"), ensure_ascii=False, separators=(",", ":"))
log("district done", len(out))
