import duckdb,json,math,re
R='villages_raw/'
c=duckdb.connect(); c.execute("INSTALL spatial; LOAD spatial; SET memory_limit='1GB'; SET threads=2;")
st=c.execute(f"""select State_LGD st, any_value(st_name) nm, count(*) pcs,
  ST_AsGeoJSON(ST_SimplifyPreserveTopology(ST_Union_Agg(ST_MakeValid(geometry::GEOMETRY)),0.03)) g,
  ST_X(ST_Centroid(ST_Union_Agg(geometry::GEOMETRY))) cx, ST_Y(ST_Centroid(ST_Union_Agg(geometry::GEOMETRY))) cy
  from '{R}parliament.parquet' group by 1""").fetchall()
acs=dict(c.execute(f"describe select * from '{R}assembly.parquet'").fetchall() and [])
cols=[r[0] for r in c.execute(f"describe select * from '{R}assembly.parquet'").fetchall()]
stc=[x for x in cols if x.lower() in ('state_lgd','st_lgd','st_code')][0]
ac=dict(c.execute(f"select try_cast({stc} as int), count(*) from '{R}assembly.parquet' group by 1").fetchall())
gp=dict(c.execute(f"select st_lgd, count(distinct gpcode) from '{R}panchayats.parquet' where gpcode<>'' group by 1").fetchall())
mcols=[r[0] for r in c.execute(f"describe select * from '{R}mgnrega.parquet'").fetchall()]
fy='fin_year' if 'fin_year' in mcols else None
mg={}
for s_,te,hh,pd in c.execute(f"""with l as (select *, row_number() over (partition by dist_lgd order by fin_year desc, case month when 'March' then 12 when 'February' then 11 when 'January' then 10 when 'December' then 9 when 'November' then 8 when 'October' then 7 when 'September' then 6 when 'August' then 5 when 'July' then 4 when 'June' then 3 when 'May' then 2 else 1 end desc) rn from '{R}mgnrega.parquet' where fin_year='2025-2026')
  select state_lgd, sum(Total_Exp), sum(Total_Households_Worked), sum(Persondays_of_Central_Liability_so_far) from l where rn=1 group by 1""").fetchall():
    mg[s_]=[round(te/100,1),int(hh or 0),int(pd or 0)]
# projection: equirectangular scaled by cos(22deg), fit to 600 wide
def proj(lon,lat): return ((lon-68)*math.cos(math.radians(22))*9.2, (37.6-lat)*9.2)
def path(geo):
    g=json.loads(geo)
    def polys_of(g):
        t=g['type']
        if t=='Polygon': return [g['coordinates']]
        if t=='MultiPolygon': return g['coordinates']
        if t=='GeometryCollection': return [p for h in g['geometries'] for p in polys_of(h)]
        return []
    polys=polys_of(g)
    out=[]
    for p in polys:
        for ring in p[:1]:
            if len(ring)<4: continue
            pts=[proj(*xy) for xy in ring]
            out.append('M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'Z')
    return ''.join(out)
AB={}
rows=[]
for s_,nm,pcs,g,cx,cy in st:
    if s_ is None: continue
    x,y=proj(cx,cy)
    rows.append({'st':s_,'n':nm.title().replace(' And ',' and ').replace(' Of ',' of '),'pc':pcs,'ac':ac.get(s_,0),'gp':gp.get(s_,0),'mg':mg.get(s_),'d':path(g),'cx':round(x,1),'cy':round(y,1)})
rows.sort(key=lambda r:r['n'])
json.dump({'meta':{'built':'2026-12-12','sources':{'outlines':'Parliamentary constituency boundaries dissolved by state (bharatlas / ECI delimitation)','pc':'Lok Sabha seats per state from the same layer','ac':'Assembly constituency polygons (bharatlas)','gp':'LGD gram panchayats (bharatlas)','mg':'MGNREGA 2025-26 latest month, MoRD via data.gov.in (bharatlas): [spend Rs cr, households worked, persondays]'}},'states':rows},open('app/data/in/india.json','w'),separators=(',',':'))
print(len(rows), sum(r['pc'] for r in rows), sum(r['ac'] for r in rows), sum(r['gp'] for r in rows))
for r in rows: print(r['st'],r['n'],r['pc'],r['ac'],r['gp'],r['mg'])
