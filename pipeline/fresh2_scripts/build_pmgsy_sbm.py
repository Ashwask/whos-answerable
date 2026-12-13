from build_common import *
m=M()
# PMGSY
d=json.load(open(RAW+'pmgsy.json')); recs=d['records']
F=['NO_OF_ROAD_WORK_SANCTIONED','NO_OF_ROAD_WORKS_COMPLETED','NO_OF_ROAD_WORKS_BALANCE','NO_OF_BRIDGES_SANCTIONED','NO_OF_BRIDGES_COMPLETED','NO_OF_BRIDGES_BALANCE','LENGTH_OF_ROAD_WORK_SANCTIONED_KM','LENGTH_OF_ROAD_WORK_COMPLETED_KM','LENGTH_OF_ROAD_WORK_BALANCE_KM','COST_OF_WORKS_SANCTIONED_LAKHS','EXPENDITURE_OCCURED_LAKHS']
g,un,hc=group(recs,'STATE_NAME','DISTRICT_NAME',m); rows={}
for k,v in g.items():
    tot=[round(sum(num(r[f]) or 0 for r in v['recs']),3) for f in F]
    bys={}
    for r in v['recs']:
        b=bys.setdefault(r['PMGSY_SCHEME'],[0,0,0,0])
        for i,f in enumerate(['LENGTH_OF_ROAD_WORK_SANCTIONED_KM','LENGTH_OF_ROAD_WORK_COMPLETED_KM','NO_OF_ROAD_WORK_SANCTIONED','NO_OF_ROAD_WORKS_COMPLETED']): b[i]=round(b[i]+(num(r[f]) or 0),3)
    h=v['hit']; rows[k]=[h[1],h[3],h[2],sorted(v['src'])]+tot+[bys]
meta={'resource_id':'d4361151-6d41-43c7-98cd-9a6cd90b5ca4','title':d['meta']['title'].strip(),'updated':d['meta']['updated_date'],'as_of':d['meta']['updated_date'][:10],
 'source_url':'https://api.data.gov.in/resource/d4361151-6d41-43c7-98cd-9a6cd90b5ca4','source_page':'https://www.data.gov.in/resource/physical-financial-progress-pradhan-mantri-gram-sadak-yojna-pmgsy-date',
 'org':'Ministry of Rural Development, Department of Rural Development (OMMAS)','frequency':'Daily','records_in_source':int(d['meta']['total']),
 'notes':['One source row per district per PMGSY scheme (PMGSY-I, II, III, RCPLWEA, PM-JANMAN, NA). Totals here are the sum across all schemes; by_scheme gives [length sanctioned km, length completed km, road works sanctioned, road works completed] per scheme.',
  'Scheme label NA (282 rows, about 20,680 km sanctioned) is unlabelled in the source; it may be PMGSY-IV but the source does not say.',
  'Units: the source column names say LAKHS for cost and expenditure, but the national total of COST_OF_WORKS_SANCTIONED_LAKHS is 424,875, which only makes sense as Rs crore (about Rs 4.25 lakh crore). Values are kept exactly as published; treat them as Rs crore and say the label is ambiguous.']}
write('pmgsy',meta,F+['by_scheme'],rows,un,hc)

# SBM-G: IHHL district coverage + GPs/Swachhagrahis + ODF blocks (older)
ih=json.load(open(RAW+'ihhl.json')); gp=json.load(open(RAW+'sbm_gp.json')); ob=json.load(open(RAW+'probe_aca19c15-9734-4546-9e2e-3948827df5e2.json'))
g1,u1,h1=group(ih['records'],'StateName','DistrictName',m)
g2,u2,h2=group(gp['records'],'statename','districtname',m)
g3,u3,h3=group(ob['records'],'statename','districtname',m)
rows={}
for k in set(g1)|set(g2)|set(g3):
    h=(g1.get(k) or g2.get(k) or g3.get(k))['hit']; src=set()
    a=[None]*3; b=[None]*2; c=[None]*2
    if k in g1:
        R=g1[k]['recs']; src|=g1[k]['src']
        t=sum(num(r['IHHLTotalAsPerDetails']) or 0 for r in R); ach=sum(num(r['IHHLTotalAch']) or 0 for r in R)
        a=[t,ach,round(100*ach/t,2) if t else None]
    if k in g2:
        R=g2[k]['recs']; src|=g2[k]['src']
        # source repeats rows per district (some with 0 GPs); per source district take the max, then sum across source districts
        per={}
        for r in R:
            p=per.setdefault(r['districtname'],[0,0]); p[0]=max(p[0],num(r['totalgrampanchayat']) or 0); p[1]=max(p[1],num(r['totalswachhagrahi']) or 0)
        b=[sum(x[0] for x in per.values()),sum(x[1] for x in per.values())]
    if k in g3:
        R=g3[k]['recs']; c=[sum(num(r['totalblock']) or 0 for r in R),sum(num(r['totalodfblock']) or 0 for r in R)]
    rows[k]=[h[1],h[3],h[2],sorted(src)]+a+b+c
un={'ihhl':u1,'gp_swachhagrahi':u2,'odf_blocks':u3}; hc={'ihhl':h1,'gp_swachhagrahi':h2,'odf_blocks':h3}
meta={'resource_id':['55acc9bf-f002-4e5c-8616-4946973cd815','bfccb323-c9d8-4e44-bcbb-570aa569b1e5','aca19c15-9734-4546-9e2e-3948827df5e2'],
 'title':['District-wise Coverage of Individual Household Latrine (IHHL) as on date','District-wise number of Gram Panchayats and Swachhagrahi as on date','District-wise number of Blocks and Open Defecation Free (ODF) Blocks as on date'],
 'updated':[ih['meta']['updated_date'],gp['meta']['updated_date'],ob['meta']['updated_date']],
 'as_of':['2024-10-08','2024-10-08','2023-10-30'],
 'source_url':['https://api.data.gov.in/resource/55acc9bf-f002-4e5c-8616-4946973cd815','https://api.data.gov.in/resource/bfccb323-c9d8-4e44-bcbb-570aa569b1e5','https://api.data.gov.in/resource/aca19c15-9734-4546-9e2e-3948827df5e2'],
 'org':'Ministry of Jal Shakti, Department of Drinking Water and Sanitation (SBM-G MIS)',
 'records_in_source':[int(ih['meta']['total']),int(gp['meta']['total']),int(ob['meta']['total'])],
 'notes':['The IHHL and GP/Swachhagrahi resources are re-stamped daily on data.gov.in (updated 2026-12-11) but every record carries Date 10/8/2024, so the underlying snapshot is 8 Oct 2024. Shown as_of 2024-10-08.',
  'ODF Plus: no district-wise ODF Plus village resource exists on data.gov.in (catalogue searched 2026-12-12). The block-wise ODF villages feed (a3b39a0d) returns only NA rows. ODF Plus figures live on the SBM-G dashboard (sbm.gov.in), not in OGD; not fetched.',
  'ODF blocks resource was last updated 2023-10-30; kept only for context.',
  'GP/Swachhagrahi source repeats rows per district (1,592 rows for about 765 districts, some with 0 GPs); max per source district used.']}
write('sbm_g',meta,['ihhl_target','ihhl_achieved','ihhl_coverage_pct','gram_panchayats','swachhagrahis','blocks_total_2023','blocks_odf_2023'],rows,un,hc)
