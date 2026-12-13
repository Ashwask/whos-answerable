import json,os
BASE='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad'
OUT=BASE+'/national/wardcheck'
rows=json.load(open(BASE+'/national/wardcheck_raw/rj/sec_ulb_totals_sep2026.json'))
sec={r[2]:int(r[3]) for r in rows}
RJ_SRC={'title':'State Election Commission Rajasthan, General Municipal Election Sep 2026, Party-wise Seat Result (Total Ward per ULB)','url':'https://sec.rajasthan.gov.in/Pri-PartyWise-WinnerCount.aspx?code=CEM','date':'2026-09 (polls 9 and 11 Sep 2026, counting 14 Sep 2026)'}
RJ_NOTE=("Rajasthan re-delimited wards in all 309 ULBs in 2025 (Section 6 notification 22.11.2024, state guidelines 13.02.2025; ward total rose to 10,244 per SEC table). "
 "Our layer is Swachh Bharat Mission (Urban) GIS from 2022, i.e. the 2019/2020 delimitation. Rajasthan wards are numbered only; there are no official ward names, so our SBM labels (locality or sample-point names) are not official names. ")
rj={'jaipur':('JAIPUR NAGAR NIGAM','Our "jaipur" layer is the 100-ward Jaipur Heritage corporation (2020). Heritage and Greater were merged in 2025 into one Jaipur Nagar Nigam of 150 wards (expanded limits, about 80 villages added Mar 2025); fully redrawn and renumbered.'),
 'jaipur-greater':('JAIPUR NAGAR NIGAM','Our layer is Jaipur Greater 150 wards (2020 split). The 2025 merger created a single Jaipur Nagar Nigam with 150 wards over Greater plus Heritage plus added villages; same count, different delimitation and numbering.'),
 'ajmer':('AJMER NAGAR NIGAM',''),'alwar':('ALWAR NAGAR NIGAM','Alwar became a Nagar Nigam; official 65 wards.'),'banswara':('BANSWARA NAGAR PARISHAD',''),
 'baran':('BARAN NAGAR PARISHAD',''),'barmer':('BARMER NAGAR PARISHAD',''),'beawar':('BEAWAR NAGAR PARISHAD',''),'bharatpur':('BHARATPUR NAGAR NIGAM',''),
 'bhilwara':('BHILWARA NAGAR NIGAM','Bhilwara became a Nagar Nigam.'),'bhiwadi':('BHIWADI NAGAR PARISHAD','Now in Khairthal-Tijara district.'),'bikaner':('BIKANER NAGAR NIGAM',''),
 'bundi':('BUNDI NAGAR PARISHAD',''),'chittaurgarh':('CHITTORGARH NAGAR PARISHAD',''),'dausa':('DAUSA NAGAR PARISHAD',''),'dhaulpur':('DHOLPUR NAGAR PARISHAD',''),
 'fatehpur':('FATEHPUR NAGAR PARISHAD','Fatehpur (Sikar district).'),'ganganagar':('GANGANAGAR NAGAR PARISHAD',''),'gangapur-city':('GANGAPUR CITY NAGAR PARISHAD',''),
 'hanumangarh':('HANUMANGARH NAGAR PARISHAD',''),'hindaun':('HINDAUNCITY NAGAR PARISHAD',''),'jhunjhunun':('JHUNJHUNU NAGAR PARISHAD',''),
 'jodhpur-north':('JODHPUR NAGAR NIGAM','Jodhpur North (80) and South (80) were merged in 2025 into one Jodhpur Nagar Nigam of 100 wards; redrawn and renumbered.'),
 'jodhpur-south':('JODHPUR NAGAR NIGAM','Jodhpur North (80) and South (80) were merged in 2025 into one Jodhpur Nagar Nigam of 100 wards; redrawn and renumbered.'),
 'karauli':('KARAULI NAGAR PARISHAD',''),'kishangarh':('KISHANGARH NAGAR PARISHAD',''),
 'kota-north':('KOTA NAGAR NIGAM','Kota North (70) and South (80) were merged into one Kota Nagar Nigam of 100 wards (state notification reported by Patrika, 15 Sep 2025); redrawn and renumbered.'),
 'south-kota':('KOTA NAGAR NIGAM','Kota North (70) and South (80) were merged into one Kota Nagar Nigam of 100 wards (state notification reported by Patrika, 15 Sep 2025); redrawn and renumbered.'),
 'nagaur':('NAGAUR NAGAR PARISHAD',''),'pali':('PALI NAGAR NIGAM','Pali upgraded to Nagar Nigam with 65 wards; our layer has 52 polygons with ids up to 64 (gaps).'),
 'sardarshahar':('SARDARSHAHAR NAGAR PARISHAD',''),'sawai-madhopur':('SAWAI MADHOPUR NAGAR PARISHAD',''),'sikar':('SIKAR NAGAR PARISHAD',''),
 'sujangarh':('SUJANGARH NAGAR PARISHAD','Our layer has an id 0 polygon (61 polygons) for a 60-ward body.'),'tonk':('TONK NAGAR PARISHAD','Official 59 wards.'),
 'udaipur':('UDAIPUR NAGAR NIGAM','Official 80 wards; our layer 70.'),
}
def load(slug):
    d=json.load(open(f'{BASE}/app/data/city/{slug}/wards.json')); return d
def write(slug,src,count,same,note,official_unit=None,name_diffs=None):
    d=load(slug); w=d['wards']
    wards={}
    for x in w:
        wards[x['id']]={'official_no':None,'official_name':None,'match':'unknown'}
    o={'city':d['meta']['city'],'official_unit':official_unit,'official_source':src,'official_count':count,'our_count':len(w),
       'our_layer':d['meta']['ward_scheme'],'same_delimitation':same,'scheme_note':note,'wards':wards,'name_diffs':name_diffs or []}
    json.dump(o,open(f'{OUT}/{slug}.json','w'),ensure_ascii=False,indent=1)
    return d['meta']['city'],len(w)
res=[]
for slug,(ulb,extra) in rj.items():
    cnt=sec[ulb]; n=len(load(slug)['wards'])
    merged=slug in ('jaipur','jaipur-greater','jodhpur-north','jodhpur-south','kota-north','south-kota')
    same=False if (merged or cnt!=n) else None
    note=RJ_NOTE+(extra+' ' if extra else '')
    if same is None: note+='Ward count equals ours, but the 2025 statewide re-delimitation means boundaries and numbering may differ; no ward-level boundary file obtained, so not confirmed.'
    else: note+='Our layer is an older delimitation (pre-2025); our ward ids do not correspond to current official ward numbers.'
    write(slug,RJ_SRC,cnt,same,note.strip(),ulb)
    res.append((slug,cnt,n,same))
for r in res: print(r)
