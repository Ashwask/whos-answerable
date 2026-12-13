from build_common import *
import duckdb
glob=[RAW+'jjm_pws/p*.csv',RAW+'jjm_pws_desc/p*.csv']
c=duckdb.connect()
c.sql(f"create table h as select * from read_csv({glob!r}, all_varchar=true, header=true, union_by_name=true)")
n_raw=c.sql("select count(*) from h").fetchall()[0][0]
c.sql("create table u as select * from h qualify row_number() over (partition by habitation_id order by data_gov_update_date desc)=1")
n_u=c.sql("select count(*) from u").fetchall()[0][0]
mx=c.sql("select min(data_gov_update_date), max(data_gov_update_date) from u").fetchall()[0]
cont=c.sql("select water_quality_contamination, count(*) from u group by 1 order by 2 desc limit 8").fetchall()
q="""select state_name, district_name, count(*) hab, sum(case when is_pws='Yes' then 1 else 0 end) hab_pws,
 sum(try_cast(households as bigint)) hh, sum(try_cast(house_connection_by_pws as bigint)) hh_tap,
 sum(try_cast(total_current_pop as bigint)) pop, sum(try_cast(sc_current_pop as bigint)) sc, sum(try_cast(st_current_pop as bigint)) st,
 sum(case when coalesce(water_quality_contamination,'NA') not in ('NA','','0') then 1 else 0 end) hab_contam, max(data_gov_update_date) upd
 from u group by 1,2"""
recs=[dict(zip(['state_name','district_name','hab','hab_pws','hh','hh_tap','pop','sc','st','hab_contam','upd'],r)) for r in c.sql(q).fetchall()]
g,un,hc=group(recs,'state_name','district_name'); rows={}
for k,v in g.items():
    R=v['recs']; s=lambda f: sum((r[f] or 0) for r in R)
    hh=s('hh'); tap=s('hh_tap')
    rows[k]=[v['hit'][1],v['hit'][3],v['hit'][2],sorted(v['src']),s('hab'),s('hab_pws'),hh,tap,round(100*tap/hh,2) if hh else None,s('pop'),s('sc'),s('st'),s('hab_contam'),max(r['upd'] for r in R)]
meta={'resource_id':'a7d77b40-59c7-4157-b29b-e114f7ec6c01','title':'Households with Piped Water Supply (PWS) under Jal Jeevan Mission (JJM)','updated':'2026-12-11T13:40:35Z','as_of':mx[1],
 'source_url':'https://api.data.gov.in/resource/a7d77b40-59c7-4157-b29b-e114f7ec6c01','source_page':'https://www.data.gov.in/catalog/jal-jeevan-mission-jjm',
 'org':'Ministry of Jal Shakti, Department of Drinking Water and Sanitation (JJM IMIS)','records_in_source':1694752,'records_fetched':n_raw,'habitations_unique':n_u,
 'record_update_dates':{'min':mx[0],'max':mx[1]},'contamination_values_top':cont,
 'notes':['Source is habitation level (one row per habitation); aggregated here to district. tap_connection_pct = sum(house_connection_by_pws)/sum(households) over habitations in the feed. Rural only (JJM).',
  'Fetched as CSV pages of 10,000 rows sorted by habitation_id. The API refuses offsets of 1,000,000 or more (returns empty), so rows 0 to 999,999 were read ascending and the remainder descending from the top; the two sets overlap slightly and are de-duplicated on habitation_id. Unsorted offset paging was found to return overlapping pages and was discarded. About 175 requests, each several seconds apart.',
  'District names are as in JJM IMIS; renamed or newly carved districts not yet in the LGD parquet are listed in lgd_join.unmatched_source_districts.',
  'Other JJM resources (Financial progress, 8.1M scheme rows; Schools with tap, 0.96M; Anganwadis with tap, 1.05M) are also habitation level and were not fetched to keep request volume modest.']}
write('jjm',meta,['habitations','habitations_with_pws','households','households_tap_connection','tap_connection_pct','population','sc_population','st_population','habitations_contamination_flag','record_update_date_max'],rows,un,hc)
