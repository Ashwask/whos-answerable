"""Build Karnataka gram panchayat accountability tables from bharatlas parquet layers.
Run: python3 -E -P build.py <raw_dir> <out_dir>
"""
import sys, json, time, os
import duckdb

RAW, OUT = sys.argv[1], sys.argv[2]
os.chdir(RAW)
c = duckdb.connect()
c.execute("INSTALL spatial; LOAD spatial;")
t0 = time.time()
def log(m): print(f"[{time.time()-t0:6.1f}s] {m}", flush=True)
def one(s): return c.execute(s).fetchone()

# ---------- GP polygons (dissolve village-level pieces by gpcode) ----------
c.execute("""
create table piece as
select gpcode, coalesce(nullif(trim(lgd_name),''), trim(gpname)) nm, lgd_status,
       coalesce(o.dtname_now, (select any_value(q.dtname_now) from 'panchayats.parquet' q
                where q.st_lgd=29 and q.dist_lgd_now=o.dt_lgd), o.dtname) dist,
       coalesce(dist_lgd_now, dt_lgd) dist_lgd,
       nullif(trim(blkname),'') blk, ST_MakeValid(geometry::GEOMETRY) g
from 'panchayats.parquet' o where o.st_lgd=29 and o.gpcode<>''
""")
c.execute("""
create table gp as
with b as (select gpcode, blk, count(*) n from piece where blk is not null group by all),
     bm as (select gpcode, arg_max(blk, n) blk, count(*) nblk from b group by 1)
select p.gpcode::int lgd, any_value(nm) nm, any_value(lgd_status) status,
       mode(dist) dist, mode(dist_lgd) dist_lgd, any_value(bm.blk) blk, any_value(bm.nblk) nblk,
       ST_MakeValid(ST_Union_Agg(g)) g
from piece p left join bm using (gpcode) group by p.gpcode
""")
c.execute("alter table gp add column cen GEOMETRY")
c.execute("update gp set cen = ST_Centroid(g)")
log(f"GPs: {one('select count(*) from gp')[0]}")

# ---------- villages per GP (LGD code join) ----------
c.execute("""
create table vil as select vil_lgd, gp_code, lgd_status from 'villages.parquet' where state_lgd=29
""")
c.execute("create table gpv as select gp_code lgd, count(*) nv from vil where gp_code>0 group by 1")

# ---------- JJM facilities: village LGD code -> GP; spatial fallback ----------
c.execute("""create table allvil as select vil_lgd, state_lgd from 'villages.parquet'""")
c.execute("""
create table jjm as
select try_cast(vill_lgd_code as int) vcode, fac_cat, fac_class,
       geometry::GEOMETRY g
from 'jjm.parquet'
where try_cast(vill_lgd_code as int) in (select vil_lgd from vil)
   or (xmin between 74.0 and 78.7 and ymin between 11.5 and 18.5)
""")
c.execute("""
create table jjm_code as
select j.*, v.gp_code lgd from jjm j join vil v on j.vcode=v.vil_lgd where v.gp_code>0
""")
# fallback: point not linked by code, and its village code is not a known village of another state
c.execute("""
create table jjm_fb_cand as
select j.* from jjm j
where not exists (select 1 from vil v where v.vil_lgd=j.vcode and v.gp_code>0)
  and not exists (select 1 from allvil a where a.vil_lgd=j.vcode and a.state_lgd<>29)
""")
c.execute("""
create table jjm_fb as
select f.fac_cat, f.fac_class, gp.lgd from jjm_fb_cand f join gp on ST_Within(f.g, gp.g)
""")
c.execute("""
create table jjm_all as
select lgd, fac_cat, fac_class, 'code' how from jjm_code
union all select lgd, fac_cat, fac_class, 'spatial' from jjm_fb
""")
c.execute("""
create table jjm_gp as
select lgd, count(*) tot,
  sum((fac_cat='water_source' and fac_class='Ground Water')::int) gw,
  sum((fac_cat='water_source' and fac_class='Surface Water')::int) sw,
  sum((fac_cat='water_source' and fac_class not in ('Ground Water','Surface Water'))::int) ow,
  sum((fac_cat<>'water_source' and fac_class='Balwadi/Aganwadi')::int) awc,
  sum((fac_cat<>'water_source' and fac_class<>'Balwadi/Aganwadi')::int) sch
from jjm_all group by 1
""")
jjm_stats = dict(
    ka_points_by_code=one("select count(*) from jjm_code")[0],
    fallback_candidates=one("select count(*) from jjm_fb_cand")[0],
    ka_points_by_spatial_fallback=one("select count(*) from jjm_fb")[0],
)
log(f"JJM {jjm_stats}")

# ---------- PMGSY habitations: point in GP polygon (no LGD code in layer) ----------
c.execute("""
create table hab as select HAB_ID, TOT_POPULA pop, geometry::GEOMETRY g
from 'habitations.parquet' where STATE_ID=17
""")
c.execute("create table hab_gp as select gp.lgd, count(*) n, sum(h.pop) pop from hab h join gp on ST_Within(h.g, gp.g) group by 1")
hab_stats = dict(ka_habitations=one("select count(*) from hab")[0],
                 assigned=one("select sum(n) from hab_gp")[0])
log(f"HAB {hab_stats}")

# ---------- PMGSY / DRRP roads: clip lines to GP polygons, length in UTM 43N ----------
c.execute("""
create table rd as select ER_ID, RoadCatego cat, geometry::GEOMETRY g
from 'roads.parquet' where STATE_ID=17
""")
c.execute("""
create table rd_gp as
select gp.lgd, r.ER_ID, r.cat,
  ST_Length(ST_Transform(ST_Intersection(r.g, gp.g), 'EPSG:4326', 'EPSG:32643', always_xy := true)) m
from rd r join gp on ST_Intersects(r.g, gp.g)
""")
c.execute("""
create table rd_sum as select lgd, count(distinct ER_ID) filter (where m>=1) n, sum(m)/1000.0 km
from rd_gp group by 1
""")
rd_total_km = one("""select sum(ST_Length(ST_Transform(g,'EPSG:4326','EPSG:32643', always_xy := true)))/1000 from rd""")[0]
rd_stats = dict(ka_line_pieces=one("select count(*) from rd")[0],
                ka_roads_distinct_er_id=one("select count(distinct ER_ID) from rd")[0],
                ka_total_km=round(rd_total_km, 1),
                roads_with_1m_inside_a_gp=one("select count(distinct ER_ID) from rd_gp where m>=1")[0],
                km_inside_gps=round(one("select sum(km) from rd_sum")[0], 1),
                line_pieces_by_category=dict(c.execute("select cat, count(*) from rd group by 1 order by 2 desc").fetchall()))
log(f"ROADS {rd_stats}")

# ---------- SAGY: LGD code in drawn_as ----------
c.execute("""
create table sagy as select panchayat, district, block, households, house_connections, mapped, why_unmapped,
  try_cast(regexp_extract(drawn_as, 'LGD ([0-9]+)', 1) as int) lgd
from 'sagy.parquet' where lower(state)='karnataka'
""")
sagy_rows = c.execute("select lgd, panchayat, district, block, households, house_connections, mapped, why_unmapped from sagy").fetchall()

# ---------- Assembly and parliament by GP centroid ----------
c.execute("""create table ac as select ac_no, ac_name, pc_no, pc_name, ST_MakeValid(geometry::GEOMETRY) g
from 'assembly.parquet' where State_LGD=29""")
c.execute("""create table pc as select pc_no, pc_name, ST_MakeValid(geometry::GEOMETRY) g
from 'parliament.parquet' where State_LGD=29""")
c.execute("""create table gp_ac as select gp.lgd, arg_min(ac.ac_no, ac.ac_no) ac_no, arg_min(ac.ac_name, ac.ac_no) ac_name,
  count(*) nhit from gp join ac on ST_Within(gp.cen, ac.g) where ac.ac_no>0 group by 1""")
c.execute("""create table gp_pc as select gp.lgd, arg_min(pc.pc_name, pc.pc_no) pc_name, count(*) nhit
  from gp join pc on ST_Within(gp.cen, pc.g) group by 1""")
# fallback for centroids outside every polygon (coast, slivers, ac_no 0 areas): nearest polygon
miss_ac = [r[0] for r in c.execute("select lgd from gp where lgd not in (select lgd from gp_ac)").fetchall()]
miss_pc = [r[0] for r in c.execute("select lgd from gp where lgd not in (select lgd from gp_pc)").fetchall()]
if miss_ac:
    c.execute(f"""insert into gp_ac select lgd, arg_min(ac_no, d), arg_min(ac_name, d), 0 from
      (select gp.lgd, ac.ac_no, ac.ac_name, ST_Distance(gp.cen, ac.g) d from gp, ac
       where ac.ac_no>0 and gp.lgd in ({','.join(map(str,miss_ac))})) group by lgd""")
if miss_pc:
    c.execute(f"""insert into gp_pc select lgd, arg_min(pc_name, d), 0 from
      (select gp.lgd, pc.pc_name, ST_Distance(gp.cen, pc.g) d from gp, pc
       where gp.lgd in ({','.join(map(str,miss_pc))})) group by lgd""")
log(f"AC fallback nearest: {len(miss_ac)}, PC fallback nearest: {len(miss_pc)}")

# ---------- assemble ----------
rows = c.execute("""
select gp.lgd, gp.nm, gp.dist, gp.blk, coalesce(gpv.nv,0),
  round(ST_Y(gp.cen),4), round(ST_X(gp.cen),4),
  coalesce(rd_sum.n,0), round(coalesce(rd_sum.km,0),2),
  coalesce(hab_gp.n,0),
  coalesce(jjm_gp.tot,0), jjm_gp.gw, jjm_gp.sw, jjm_gp.ow, jjm_gp.sch, jjm_gp.awc,
  gp_ac.ac_no, gp_ac.ac_name, gp_pc.pc_name, gp.status, gp.nblk, gp.dist_lgd, hab_gp.pop
from gp left join gpv using (lgd) left join rd_sum using (lgd) left join hab_gp using (lgd)
left join jjm_gp using (lgd) left join gp_ac using (lgd) left join gp_pc using (lgd)
order by gp.dist, gp.blk, gp.nm
""").fetchall()

gp_codes = {r[0] for r in rows}
sagy_by = {}
sagy_unmatched = []
for lgd, pan, dist, blk, hh, conn, mapped, why in sagy_rows:
    if lgd in gp_codes:
        sagy_by[lgd] = dict(households=hh, house_connections=conn)
    else:
        sagy_unmatched.append(dict(panchayat=pan, district=dist, block=blk, lgd=lgd, why=why or "LGD code not among drawn GPs"))

def tc(s):
    if not s or not s.isupper():
        return s
    import re
    return re.sub(r"\((Sc|St)\)", lambda m: "(" + m.group(1).upper() + ")", s.title())

gps = []
for r in rows:
    (lgd, nm, dist, blk, nv, lat, lon, rn, rkm, hn, jt, gw, sw, ow, sch, awc, acn, acname, pcname, status, nblk, dlgd, pop) = r
    parts = [(k, v) for k, v in (("GW", gw), ("SW", sw), ("OW", ow), ("SCH", sch), ("AWC", awc)) if v]
    brk = ";".join(f"{k}:{v}" for k, v in parts)
    gps.append([lgd, tc(nm), dist, tc(blk), nv, lat, lon, rn, rkm, hn, None, jt, brk,
                1 if lgd in sagy_by else 0, acn, tc(acname), tc(pcname)])

def cov(i, test=lambda v: v not in (None, 0, "")):
    return sum(1 for g in gps if test(g[i]))

counts = dict(
    gps=len(gps),
    districts=len({g[2] for g in gps}),
    blocks=len({(g[2], g[3]) for g in gps}),
    gps_with_villages=cov(4), villages_linked=sum(g[4] for g in gps),
    gps_with_roads=cov(7), gps_with_habitations=cov(9), gps_with_jjm=cov(11),
    sagy_gps=cov(13), sagy_listed_karnataka=len(sagy_rows), sagy_unmatched=len(sagy_unmatched),
    gps_with_ac=cov(14), gps_with_pc=cov(16),
    ac_assigned_by_nearest=len(miss_ac), pc_assigned_by_nearest=len(miss_pc),
    distinct_ac=len({g[14] for g in gps if g[14]}), distinct_pc=len({g[16] for g in gps if g[16]}),
    gps_not_in_current_lgd=sum(1 for r in rows if r[19] != "current"),
    gps_spanning_two_blocks=sum(1 for r in rows if (r[20] or 0) > 1),
    roads=rd_stats, habitations=hab_stats, jjm=jjm_stats,
)

meta = dict(
    title="Karnataka gram panchayat accountability table",
    built="2026-12-12",
    fields=["lgd", "name", "district", "block", "villages", "lat", "lon", "pmgsy_roads", "pmgsy_km",
            "hab_total", "hab_connected", "jjm_total", "jjm_breakdown", "sagy", "ac_no", "ac_name", "pc_name"],
    field_notes={
        "lgd": "Gram panchayat LGD code (gpcode in lgd_panchayats)",
        "name": "LGD current name where listed, else NIC Bharatmaps name",
        "district": "District LGD places the GP in today (dtname_now), else the 2023 map district",
        "block": "Block (taluk panchayat) name; for GPs drawn across two blocks, the block with most pieces",
        "villages": "Count of lgd_villages polygons whose gp_code equals the GP code",
        "lat/lon": "Centroid of the dissolved GP polygon, WGS84, 4 decimals",
        "pmgsy_roads": "Distinct GeoSadak road segments (ER_ID) with at least 1 m inside the GP polygon; a segment crossing GPs counts in each",
        "pmgsy_km": "Km of GeoSadak road line inside the GP polygon (clipped, measured in UTM 43N). All DRRP categories, not only PMGSY-built roads",
        "hab_total": "PMGSY habitation points falling inside the GP polygon",
        "hab_connected": "Always null: the habitations layer has no connectivity field",
        "jjm_total": "JJM facility points linked to the GP",
        "jjm_breakdown": "GW ground-water source; SW surface-water source; OW other water source (rain, traditional, others); SCH school; AWC anganwadi. Zero counts omitted, ';' separated",
        "sagy": "1 if the GP is on the SAGY list (JJM priority-areas report, marked 29 Nov 2023), else 0. No adoption year in source",
        "ac_no/ac_name": "Assembly constituency containing the GP centroid",
        "pc_name": "Lok Sabha constituency containing the GP centroid",
    },
    district_lgd={d: l for d, l in sorted({(r[2], r[21]) for r in rows})},
    district_lgd_note="District name to LGD district code; join to ka_mgnrega.json on dist_lgd (MGNREGA uses older names such as Ramanagara for 631, now Bengaluru South)",
    sagy_detail={str(k): v for k, v in sagy_by.items()},
    sagy_detail_note="Households and household tap connections for SAGY GPs, as the JJM priority-areas report lists them",
    sagy_unmatched=sagy_unmatched,
    counts=counts,
    sources=[
        dict(layer="lgd_panchayats", via="bharatlas (urbanmorph/geodata)", origin="Local Government Directory (LGD); boundaries from NIC Bharatmaps; compiled by ramSeraph/indian_admin_boundaries", licence="CC0-1.0"),
        dict(layer="lgd_villages", via="bharatlas", origin="LGD; boundaries from NIC Bharatmaps; compiled by ramSeraph/indian_admin_boundaries", licence="CC0-1.0"),
        dict(layer="pmgsy_roads", via="bharatlas", origin="PMGSY GeoSadak / OMMS, Ministry of Rural Development; compiled by ramSeraph/indianopenmaps (DataMeet community)", licence="GODL-India"),
        dict(layer="pmgsy_habitations", via="bharatlas", origin="PMGSY GeoSadak / OMMS, Ministry of Rural Development; compiled by ramSeraph/indianopenmaps (updated 20 Oct 2024)", licence="GODL-India"),
        dict(layer="jjm_facilities", via="bharatlas", origin="Jal Jeevan Mission, Ministry of Jal Shakti; compiled by ramSeraph/indianopenmaps", licence="CC0-1.0 from the compiler; publisher states no open licence"),
        dict(layer="sagy_panchayats", via="bharatlas", origin="Ministry of Rural Development SAGY list, via the JJM priority-areas report (ejalshakti.gov.in)", licence="CC0-1.0"),
        dict(layer="lgd_assembly", via="bharatlas", origin="Local Government Directory; compiled by yashveeeeeeer/india-geodata", licence="CC0-1.0"),
        dict(layer="lgd_parliament", via="bharatlas", origin="Local Government Directory; compiled by yashveeeeeeer/india-geodata", licence="CC0-1.0"),
    ],
    catalog="https://raw.githubusercontent.com/urbanmorph/geodata/HEAD/catalog.json",
    credit="Data via bharatlas (bharatlas.com, urbanmorph/geodata). Original sources and licences as listed.",
)
with open(os.path.join(OUT, "ka_gp.json"), "w") as f:
    json.dump(dict(meta=meta, gps=gps), f, ensure_ascii=False, separators=(",", ":"))

# ---------- MGNREGA per district ----------
mcols = ["dist_lgd", "dtname", "fin_year", "month", "Total_Exp", "Wages", "Material_and_skilled_Wages",
         "Total_Adm_Expenditure", "Persondays_of_Central_Liability_so_far", "Women_Persondays", "SC_persondays",
         "ST_persondays", "Total_Households_Worked", "Total_Individuals_Worked",
         "Total_No_of_HHs_completed_100_Days_of_Wage_Employment", "Average_days_of_employment_provided_per_Household",
         "Average_Wage_rate_per_day_per_person", "percentage_payments_gererated_within_15_days",
         "Number_of_GPs_with_NIL_exp", "Total_No_of_Active_Job_Cards"]
mrows = c.execute(f"select {', '.join(mcols)} from 'mgnrega.parquet' where state_lgd=29 order by dtname").fetchall()
def rnd(v):
    return round(v, 2) if isinstance(v, float) else v
mg = dict(
    meta=dict(
        title="Karnataka MGNREGA by district, latest snapshot",
        fields=mcols,
        units="Total_Exp, Wages, Material_and_skilled_Wages, Total_Adm_Expenditure in Rs lakh; persondays in days; Average_Wage_rate in Rs per day",
        note="Each district's latest cumulative snapshot of the financial year as published; 'month' gives the snapshot month. Persondays = Persondays_of_Central_Liability_so_far.",
        source=dict(layer="mgnrega_districts", via="bharatlas (urbanmorph/geodata)", origin="District-wise MGNREGA Data at a Glance, Ministry of Rural Development, data.gov.in", licence="GODL-India"),
        districts=len(mrows),
    ),
    rows=[[rnd(v) for v in r] for r in mrows],
)
with open(os.path.join(OUT, "ka_mgnrega.json"), "w") as f:
    json.dump(mg, f, ensure_ascii=False, separators=(",", ":"))
print(json.dumps(counts, indent=1))
log("done")
