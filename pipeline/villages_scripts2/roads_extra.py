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

c.execute("""
create table hab as select HAB_ID, TOT_POPULA pop, geometry::GEOMETRY g
from 'habitations.parquet' where STATE_ID=17
""")
c.execute("create table hab_gp as select gp.lgd, count(*) n, sum(h.pop) pop from hab h join gp on ST_Within(h.g, gp.g) group by 1")

c.execute("""create table rd as select ER_ID, RoadCatego cat, RoadOwner own, geometry::GEOMETRY g from 'roads.parquet' where STATE_ID=17""")
c.execute("""create table rd_gp as select gp.lgd, r.cat, r.own,
  ST_Length(ST_Transform(ST_Intersection(r.g, gp.g), 'EPSG:4326', 'EPSG:32643', always_xy := true)) m
  from rd r join gp on ST_Intersects(r.g, gp.g)""")
own=c.execute("select lgd, own, sum(m)/1000 from rd_gp group by 1,2").fetchall()
cat=c.execute("select lgd, cat, sum(m)/1000 from rd_gp group by 1,2").fetchall()
pop=c.execute("select lgd, pop, n from hab_gp").fetchall()
out={}
for l,o,k in own: out.setdefault(l,{'o':{},'c':{}})['o'][o or 'NA']=round(k,2)
for l,o,k in cat: out.setdefault(l,{'o':{},'c':{}})['c'][o or 'NA']=round(k,2)
for l,p,n in pop: out.setdefault(l,{'o':{},'c':{}})['p']=int(p or 0)
json.dump(out,open(os.path.join(OUT,'ka_gp_roads.json'),'w'),separators=(',',':'))
log(f"done {len(out)}")
