import json,re
S='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/'
F=S+'fresh/'
# MPLADS parsed
raw=json.load(open(F+'mplads_ka/esakshi_tiles_ka_2026-12-12.json'))
def num(s): s=re.sub(r'[^0-9.]','',s or ''); return float(s) if s else None
rows=[]
for x in raw:
    house,mid,name=x['when'].split('|',2); b=json.loads(x['body'])
    g=lambda k,i: num(b.get(k,[None]*3)[i]) if b.get(k) else None
    rows.append({'house':'Lok Sabha' if house=='lok' else 'Rajya Sabha','esakshi_mp_id':int(mid),'name':name,
      'allocated_rs':g("Allocated Limit for Hon'ble MPs",0),'expenditure_rs':g('Expenditure on Completed and On-going Works as on Date',0),
      'works_recommended':g('Works Recommended',0),'recommended_rs':g('Works Recommended',1),
      'works_sanctioned':g('Works Sanctioned',0),'sanctioned_rs':g('Works Sanctioned',1),
      'works_completed':g('Works Completed',0),'completed_rs':g('Works Completed',1),
      'status':'official','source':'https://mplads.mospi.gov.in/digigov/dashboard.html','as_of':'2026-12-12'})
json.dump({'meta':{'source':'MPLADS eSAKSHI public dashboard (MoSPI), POST https://mplads.mospi.gov.in/rest/PreLoginDashboardData/getTilesData, same request bodies the dashboard sends','fetched':'2026-12-12','previous_capture':'2026-12-11 (net/allmp.json)','changed_since_previous':['BASAVARAJ BOMMAI: works recommended Rs 10.98 Cr to Rs 11.08 Cr (182 works, unchanged count)','VISHWESHWAR HEGDE KAGERI: works recommended 161 (Rs 10.60 Cr) to 198 (Rs 12.74 Cr)'],'note':'First pass returned expenditure 0.00 for SUNIL BOSE; immediate re-request returned Rs 5.43 Cr (unchanged), so the zero was a transient portal response and is not used.'},'rows':rows},open(F+'mplads_ka/mplads_ka_2026-12-12.json','w'),ensure_ascii=False,separators=(',',':'))

mg=json.load(open(F+'mgnrega_2026_27.json'))['meta']
fr=[
 {'dataset':'MGNREGA district-wise at a glance','used_as_of':'FY 2025-26 full year (March 2026), via bharatlas MGNREGA_Districts_2025_26.parquet (bharatlas fetched 2026-11-19)','latest_as_of':'FY 2026-27, month label April 2026 only; data.gov.in resource updated 2026-12-11T17:00:24Z','refreshed':True,'path':'fresh/mgnrega_2026_27.json (+ fresh/mgnrega_lgd_map.json, raw in fresh/_dl/mgnrega/)','source':'https://api.data.gov.in/resource/ee03643a-ee4c-48c2-ac30-9f2ff26ab722','note':'FY 2026-27 is early-April cumulative only; keep 2025-26 as the full-year figure and show 2026-27 as partial.'},
 {'dataset':'Vonter/blr-municipal-accounts (bills.csv.zip)','used_as_of':'commit 14b88093d1 (2026-12-05); latest bill date 2026-12-11','latest_as_of':'commit 14b88093d1 (2026-12-05)','refreshed':False,'path':'oss/data/bills.csv.zip (git blob c1220f43dcb3 identical to HEAD)','source':'https://github.com/Vonter/blr-municipal-accounts'},
 {'dataset':'Vonter/blr-tenders-bids (tenders.csv.zip)','used_as_of':'commit d405c52e84 (2026-12-05); latest tender published 2026-12-04','latest_as_of':'commit d405c52e84 (2026-12-05)','refreshed':False,'path':'oss/data/tenders.csv.zip (blob d4169d388dcd identical to HEAD)','source':'https://github.com/Vonter/blr-tenders-bids'},
 {'dataset':'Vonter/bbmp-citizen-grievances (citizen-grievances.csv.gz)','used_as_of':'commit d5f684c452 (2026-12-07); latest grievance 2026-12-06','latest_as_of':'commit d5f684c452 (2026-12-07)','refreshed':False,'path':'oss/data/grievances.csv.gz (blob 6b9893911baa identical to HEAD)','source':'https://github.com/Vonter/bbmp-citizen-grievances'},
 {'dataset':'Vonter/karnataka-projects-works (projects.csv.zip)','used_as_of':'commit 4203930f9b (2026-12-10); latest project last_updated 2026-12-09','latest_as_of':'commit 4203930f9b (2026-12-10)','refreshed':False,'path':'ka/projects.csv.zip (blob ed30a2840b20 identical to HEAD)','source':'https://github.com/Vonter/karnataka-projects-works'},
 {'dataset':'Vonter/city-officials','used_as_of':'downloaded 2026-12-12 (after last commit)','latest_as_of':'commit 4f4057c1bc (2026-12-08)','refreshed':False,'path':'national/orgs/data/vonter_city_officials/ (owned by orgs collector; not touched)','source':'https://github.com/Vonter/city-officials','note':'Orgs collector skipped Bengaluru rows; repo has BLR updates for police, BDA, labour dept on 2026-12-08 if a BLR officials layer is wanted.'},
 {'dataset':'MPLADS eSAKSHI, Karnataka MPs (28 LS + 14 RS)','used_as_of':'2026-12-11 capture','latest_as_of':'2026-12-12 (live dashboard)','refreshed':True,'path':'fresh/mplads_ka/esakshi_tiles_ka_2026-12-12.json (raw, same format as net/allmp.json entries) and fresh/mplads_ka/mplads_ka_2026-12-12.json (parsed)','source':'https://mplads.mospi.gov.in/digigov/dashboard.html','note':'2 of 42 MPs changed: Bommai and Kageri works recommended rose.'},
 {'dataset':'urbanmorph/city Bengaluru budgets (5 corporations, FY 2026-27: summaries, line items, speech projects, function mapping)','used_as_of':'commit 1b18de3896 (2026-05-17), FY 2026-27','latest_as_of':'commit 1b18de3896 (2026-05-17), FY 2026-27','refreshed':False,'path':'budget/*.json (all 16 git blobs identical to HEAD)','source':'https://github.com/urbanmorph/city','note':'FY 2027-28 budgets not due until early 2027.'},
 {'dataset':'bharatlas layers (lgd_panchayats, lgd_villages, lgd_parliament, lgd_assembly, pmgsy_habitations, pmgsy_roads, jjm_facilities, sagy_panchayats, mgnrega_districts)','used_as_of':'catalog.json identical to current urbanmorph/geodata HEAD; upstream last changed 2026-03-08 to 2026-03-11 (source_check 2026-11-18/19)','latest_as_of':'same catalog (repo HEAD commit 2026-12-12 is UI only)','refreshed':False,'path':'villages_raw/*.parquet','source':'https://raw.githubusercontent.com/urbanmorph/geodata/HEAD/catalog.json','note':'Only mgnrega_districts has newer official data upstream (FY 2026-27), handled by the MGNREGA row above.'},
 {'dataset':'CityFinance ULB income statements (Karnataka), via bharatlas cityfinance_ulbs','used_as_of':'bharatlas fetch 2026-11-15; Karnataka standardised to 2022-23 (245 ULBs), 2023-24 for BBMP and Hubli-Dharwad','latest_as_of':'CityFinance Karnataka ledger lastUpdated 2024-09-26, latest standardised year 2023-24 (BBMP and Hubli-Dharwad only); no standardised 2024-25','refreshed':False,'path':'cityfin/cf.parquet','source':'https://www.cityfinance.in/api/v1/ledger/lastUpdated?state=5dcf9d7316a06aed41c748ec','note':'Unaudited raw 2023-24 and 2024-25 annual accounts (PDF/Excel) are listed for some Karnataka ULBs (modified 2026-11-07) but are not standardised; not ingested.'},
]
json.dump(fr,open(F+'freshness.json','w'),ensure_ascii=False,indent=1)
print('ok')
