import json,re,difflib,os
B='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad'
OUT=B+'/national/wardcheck'; RAW=B+'/national/wardcheck_raw'
def ours(slug):
    return json.load(open(f'{B}/app/data/city/{slug}/wards.json'))['wards']
def unk(ws,note=None):
    return {w['id']:{'official_no':None,'official_name':None,'match':'unknown',**({'note':note} if note else {})} for w in ws}
def write(slug,d):
    s=json.dumps(d,ensure_ascii=False,indent=1)
    assert '—' not in s and '–' not in s, slug
    open(f'{OUT}/{slug}.json','w').write(s+'\n')

# ---------- PUNE ----------
wiki=open(RAW+'/2026_Pune_Municipal_Corporation_election.wiki').read()
pw=[(int(a),b.strip()) for a,b in re.findall(r'! rowspan="\d" \|(\d+)\n! rowspan="\d" \|([^\n]+)',wiki)]
bm=open(RAW+'/pune/bm.js').read()
slugs=sorted(set(re.findall(r'"/booth/([^"]+)"',bm)))
def norm(s): return re.sub(r'[^a-z]','',s.lower())
used=set(); prabhags=[]
for no,nm in pw:
    best=max(slugs,key=lambda s: difflib.SequenceMatcher(None,norm(nm),norm(s)).ratio() if s not in used else -1)
    used.add(best)
    prabhags.append({'no':no,'name_reported':nm.replace('–','-'),'pmc_official_slug':best,'seats':5 if no==38 else 4})
pune=ours('pune')
# 2022 final renames (Punekar News 17 May 2022) checked against our names
renamed_2022={4:'East Kharadi - Wagholi',5:'West Kharadi - Vadgaon Sheri',6:'Vadgaon Sheri - Ramwadi',11:'Bopodi - Savitribai Phule Pune University',15:'Gokhalenagar - Vadarwadi',17:'Shaniwar peth - Navi Peth',19:'Chhatrapati Shivaji Maharaj Stadium - Rasta peth',20:'Pune Station -Matoshri Ramabai Ambedkar Road',21:'Koregaon park - Mundhwa',22:'Manjari Bk. - Shewalwadi',26:'Wanwadi Gaothan - Vaiduwadi',27:'Kasewadi - Lohiyanagar',28:'Mahatma Phule Smarak -Bhavani Peth',29:'Ghorpade peth Udyan - Mahatma Phule Mandai',32:'Bhusari colony - Bavdhan Khurd',33:'Ideal colony - Mahatma Society',40:'Bibvewadi - Gangadham',44:'Kale Boratenagar - Sasanenagar',49:'Balajinagar - Shankar Maharaj Math',51:'Vadgaon Bk - Manikbaug'}
wards={}
for w in pune:
    i=int(w['id'])
    e={'official_no':None,'official_name':None,'match':'unknown','layer_2022_prabhag':i,'layer_2022_name':w['name']}
    if i in renamed_2022: e['note_2022']='final 2022 name (after the May 2022 renaming of 20 prabhags) matches ours'
    wards[w['id']]=e
write('pune',{
 'city':'Pune','slug':'pune','checked':'2026-12-12',
 'official_source':{'title':'Pune Municipal Corporation, General Election 2025-26: final ward structure (41 prabhags), published 6 Oct 2025 after SEC approval; PMC website lists the 41 prabhags as booth pages','url':'https://www.pmc.gov.in/en/election','date':'2025-10-06'},
 'supporting_sources':[
  {'title':'PMC site build manifest listing /booth/<prabhag> pages (41 official prabhag names, slug form)','url':'https://www.pmc.gov.in/_next/static/QGq24Nv_pVmuj2lqcQteE/_buildManifest.js','date':'2026-12-12'},
  {'title':'2026 Pune Municipal Corporation election (Wikipedia, results table with prabhag numbers and names)','url':'https://en.wikipedia.org/wiki/2026_Pune_Municipal_Corporation_election','date':'2026-12-12','status':'reported'},
  {'title':'Pune Civic Polls: PMC Finalises 41 Wards With 165 Corporator Seats (Free Press Journal)','url':'https://www.freepressjournal.in/pune/pune-civic-polls-pmc-finalises-41-wards-with-165-corporator-seats','status':'reported'},
  {'title':'Pune: PMC Changes Names Of 20 Wards In Final Ward Structure (Punekar News, 17 May 2022), for the 58-prabhag 2022 list','url':'https://www.punekarnews.in/?p=110881','date':'2022-05-17','status':'reported'}],
 'official_count':41,'official_seats':165,'our_count':58,'same_delimitation':False,
 'scheme_note':'Our layer is the 58-prabhag three-member structure of the 2022 final ward formation (173 seats; never used, the 2022 process was cancelled). The Jan 2026 election used a fresh 2025 delimitation: 41 prabhags, 40 of four members and prabhag 38 (Balajinagar-Ambegaon-Katraj) of five, 165 seats, draft 22 Aug 2025, final 6 Oct 2025. Numbers and boundaries differ completely (e.g. our 1 Dhanori - Vishrantwadi vs 2026 prabhag 1 Kalas-Dhanori-Lohegaon), so no our_id maps one to one to a 2026 prabhag; mapping needs the 2026 boundary file, which was not obtained. Our 58 names agree with the 2022 final list wherever checked (all 20 prabhags renamed in May 2022 carry the final names). Note: bharatlas wards_pune_2025.geojson is the 15 ward offices (admin), not election prabhags.',
 'official_wards':prabhags,
 'wards':wards,'name_diffs':[]})

# ---------- PCMC ----------
pc_names=['Chikhali Gaothan-More Wasti','Moshi-Borhadewadi','Charholi-Dudulgaon','Dighi-Bopkhel','Gawali Nagar-Chakrapani Wasahat','Dhawade Wasti-Sadguru Nagar','Bhosari Gaothan-Sandvik Colony','Indrayani Nagar-Balaji Nagar','Nehru Nagar-Kharalwadi','Sambhaji Nagar-Morwadi','Krishna Nagar-Gharakul Project','Talawade Gaothan-Rupi Nagar','Nigdi Gaothan-Yamuna Nagar','Chinchwad Railway Station-Akurdi Gaothan','Nigdi-Pradhikaran','Ravet-Kiwale','Walhekarwadi-Chinchwade Nagar','Chinchwad Gaothan-Keshav Nagar','Empire Estate-Anand Nagar','Sant Tukaram Nagar-Kasarwadi','Pimpri Gaon-Jijamata Hospital','Kalewadi-Nade Nagar','Thergaon Gaothan-Padwal Nagar','Ganesh Nagar-Padamji Paper Mill','Punawale-Tathawade','Pimple Nilakh-Kaspate Wasti','Kalewadi-Rahatani Gaothan','Pimple Saudagar','Pimple Gurav-Javalkar Nagar','Dapodi-Phugewadi','Navi Sangvi-Vinayak Nagar','Sangvi Gaothan']
pc=ours('pimpri-chinchwad')
write('pimpri-chinchwad',{
 'city':'Pimpri-Chinchwad','slug':'pimpri-chinchwad','checked':'2026-12-12',
 'official_source':{'title':'PCMC election page (General Election 2025-26): prabhag 1 to 32 pages, returning-officer result PDFs grouped by prabhag','url':'https://www.pcmcindia.gov.in/electionNew','date':'2026-01-16'},
 'supporting_sources':[
  {'title':'Pimpri-Chinchwad Municipal Corporation Elections: Check Ward-Wise Reservation List (Free Press Journal, 12 Nov 2025), source of the 32 prabhag names','url':'https://www.freepressjournal.in/pune/pimpri-chinchwad-municipal-corporation-elections-check-ward-wise-reservation-list-for-upcoming-pcmc-polls','date':'2025-11-12','status':'reported'},
  {'title':'PCMC publishes final ward structure after SEC orders changes (Free Press Journal)','url':'https://www.freepressjournal.in/pune/pimpri-chinchwad-pcmc-publishes-final-ward-structure-ahead-of-elections-after-maharashtra-election-commission-orders-changes','status':'reported'}],
 'official_count':32,'official_seats':128,'our_count':64,'same_delimitation':False,
 'scheme_note':'2026 election: 32 four-member prabhags, 128 seats, final structure notified about 6 Oct 2025. Our layer (DataMeet, 66 polygons, ward numbers 1 to 64 with 58 and 64 each split in two, zones A to F) is an older single/two-member ward scheme, most likely the 2012 64-prabhag council of 128 seats (64 x 2); that year was not confirmed from an official source. Our zone letters are the old 6 zones; PCMC now has 8 ward offices (A to H). No one-to-one mapping from our 64 ids to the 32 prabhags without a 2025 boundary file. Our names are placeholders ("Ward N"); the 32 official prabhag names are listed in official_wards.',
 'official_wards':[{'no':i+1,'name_reported':n,'seats':4} for i,n in enumerate(pc_names)],
 'wards':unk(pc,'older scheme; 2026 prabhag not derivable from source'),'name_diffs':[]})

# ---------- generic layer-outdated cities ----------
def generic(slug,city,src,sup,oc,seats,note,ow=None,wardnote='older scheme; 2026 prabhag not derivable from source'):
    ws=ours(slug)
    d={'city':city,'slug':slug,'checked':'2026-12-12','official_source':src,'supporting_sources':sup,
       'official_count':oc,'official_seats':seats,'our_count':len(ws),'same_delimitation':False,'scheme_note':note}
    if ow: d['official_wards']=ow
    d['wards']=unk(ws,wardnote); d['name_diffs']=[]
    write(slug,d)

generic('thane','Thane',
 {'title':'No change in the final Thane ward structure despite 269 objections (Navbharat Live); TMC official PDF not reachable (thanecity.gov.in election section still shows the 2022 process)','url':'https://navbharatlive.com/maharashtra/thane/no-change-in-the-final-thane-ward-structure-despite-269-objections-the-ward-structure-remains-the-same-1381735.html','date':'2025-10','status':'reported'},
 [{'title':'Thane draft ward structure of 131 seats announced (Navbharat Live)','url':'https://navbharatlive.com/maharashtra/thane/draft-ward-structure-of-131-seats-of-thane-municipal-corporation-announced-objections-invited-from-the-general-public-till-september-4-1329657.html','status':'reported'},
  {'title':'No change in the final Thane ward structure despite 269 objections (Navbharat Live)','url':'https://navbharatlive.com/maharashtra/thane/no-change-in-the-final-thane-ward-structure-despite-269-objections-the-ward-structure-remains-the-same-1381735.html','status':'reported'},
  {'title':'Thane Municipal Corporation reservation lottery for 2025 civic polls (Free Press Journal)','url':'https://www.freepressjournal.in/mumbai/thane-municipal-corporation-holds-reservation-lottery-for-2025-civic-polls-66-seats-reserved-for-women','status':'reported'}],
 33,131,
 'Jan 2026 election: 33 prabhags, 32 of four members and prabhag 29 of three, 131 seats; the final structure kept the draft unchanged. Prabhags are numbered, with no official locality names found. Our 47-polygon layer (OpenCity, LGD "Ward No.N", census town code 802787) matches neither the 2017 nor the 2025 33-prabhag scheme; its year is unknown (possibly an older single-member or administrative layer). No mapping possible from source.')

generic('navi-mumbai','Navi Mumbai',
 {'title':'NMMC holds reservation lottery for 111 seats across 28 wards (27 four-member, 1 three-member) under SEC-approved structure (Free Press Journal); NMMC official PDF not located','url':'https://www.freepressjournal.in/mumbai/maharashtra-local-body-elections-2025-nmmc-holds-transparent-reservation-lottery-for-111-seats-across-28-wards-in-navi-mumbai','date':'2025-11','status':'reported'},
 [{'title':'NMMC holds reservation lottery for 111 seats across 28 wards (Free Press Journal)','url':'https://www.freepressjournal.in/mumbai/maharashtra-local-body-elections-2025-nmmc-holds-transparent-reservation-lottery-for-111-seats-across-28-wards-in-navi-mumbai','status':'reported'}],
 28,111,
 'Our 111 polygons are the 2015 single-member ward formation (111 wards, one corporator each). The Jan 2026 election grouped the city into 28 multi-member prabhags with the same 111 seats; 2015 ward numbers 1 to 111 are not the 2026 prabhag numbers 1 to 28. Official prabhag names not found. No mapping from source.')

generic('kalyan-dombivli','Kalyan-Dombivli',
 {'title':'KDMC election 2026: 31 panels (prabhags), 122 seats (Navbharat Live); KDMC official page is JavaScript-rendered and was not read','url':'https://navbharatlive.com/maharashtra/thane/kalyan-kdmc-election-2026-voting-preparation-1517006.html','date':'2026-01','status':'reported'},
 [{'title':'KDMC site section: General Election 2025 draft prabhag rachana','url':'https://kdmc.gov.in/SectionInformation.html?editForm&rowId=743&page='},{'title':'KDMC election 2026 voting preparation: 31 panels, 1,548 polling stations (Navbharat Live)','url':'https://navbharatlive.com/maharashtra/thane/kalyan-kdmc-election-2026-voting-preparation-1517006.html','status':'reported'},
  {'title':'Kalyan-Dombivli Municipal Corporation results 2026, 122 seats (India TV)','url':'https://www.indiatvnews.com/maharashtra/kalyan-dombivli-municipal-corporation-results-2026-live-updates-122-wards-counting-leading-trailing-party-candidates-bjp-shiv-sena-ncp-reactions-1025487','status':'reported'}],
 31,122,
 'Jan 2026 election: 122 seats in 31 multi-member prabhags (count reported, the KDMC page is JavaScript-rendered and the official PDF was not read). Our 123 polygons (OpenCity, LGD codes) are the single-member ward scheme of 2015 (122 wards; one extra polygon). Official prabhag names not found. No mapping from source.')

generic('vasaivirar','Vasai-Virar',
 {'title':'Vasai-Virar City Municipal Corporation, Antim Prabhag Rachana, Sarvatrik Nivadnuk 2025 (final ward structure, prabhag 1 to 29 PDFs; publication notice 6 Oct 2025; notification 8 Oct 2025)','url':'https://vvcmc.in/election/','date':'2025-10-06'},
 [{'title':'Final ward structure prabhag 1 to 29 (combined PDF)','url':'https://vvcmc.in/wp-content/uploads/2025/10/FInal_election_2025_1_to_29.pdf','date':'2025-10'},
  {'title':'Vasai-Virar reservation announced for 115 seats across 29 wards (Free Press Journal)','url':'https://www.freepressjournal.in/mumbai/maharashtra-local-body-elections-2025-vasai-virar-municipal-corporation-reservation-announced-for-115-seats-across-29-wards-video','status':'reported'}],
 29,115,
 'Official: 29 prabhags, 115 seats (2025 final ward structure). Our SBM layer has 115 single-member wards (SBM records Jan 2022), i.e. the 2015 single-member scheme; numbering 1 to 115 is not the 2026 prabhag numbering. Our ward 3 name "Ward 3,Prabhag A" is an SBM artefact. No mapping from source.')

generic('aurangabad','Chhatrapati Sambhajinagar (Aurangabad)',
 {'title':'Chhatrapati Sambhajinagar Municipal Corporation General Election 2025, Final Ward Composition (approved by SEC order dated 01/10/2025), Annexure 2A ward coverage','url':'https://www.chhsambhajinagarmc.org/corporation-election-2025-26','date':'2025-10-01'},
 [{'title':'Annexure 2A (English): extent of ward boundaries and description, 29 prabhags','url':'https://www.chhsambhajinagarmc.org/assets/300/2025/10/mediafiles/Annex-2A_English_.pdf','date':'2025-10'},
  {'title':'11 lakh voters to decide fate of 115 corporators from 29 prabhags (Lokmat Times)','url':'https://www.lokmattimes.com/aurangabad/11-lakh-voters-to-decide-fate-of-115-corporators-from-29-prabhags','status':'reported'}],
 29,115,
 'Official: 29 prabhags (28 of four members, prabhag 29 of three), 115 seats; the official annexure has no prabhag names ("Name of the Ward if any" blank), only coverage lists. Our SBM layer (115 single-member named wards, records Mar 2022) is an older single-member scheme (2015 had 113 seats; the 115 polygons may be a later single-member revision; year not confirmed). Single-member ward numbers are not 2026 prabhag numbers. Locality evidence: our wards 1 Harsool, 2 Bhagatsing Nagar/Mhasoba Nagar, 3 Ekata Nagar, 4 Chetana Nagar/Raj Nagar all appear in the coverage list of 2026 prabhag 1, but the annexure text is OCR-garbled so no systematic mapping was made.')

generic('kmc','Kolhapur',
 {'title':'Kolhapur Municipal Corporation, Final Ward Formation For General Election 2025 (ward maps, 20 prabhags)','url':'https://web.kolhapurcorporation.gov.in/getDownloadPdfFile/530/12','date':'2025'},
 [{'title':'Kolhapur election results 2026 ward-wise winners, 81 seats (India TV)','url':'https://www.indiatvnews.com/maharashtra/kolhapur-election-results-2026-full-complete-list-of-party-and-ward-wise-winners-names-bjp-congress-shiv-sena-municipal-corporation-polls-2026-01-16-1025252','status':'reported'}],
 20,81,
 'Identification: SBM ULB "Kmc" code 802887 is Kolhapur Municipal Corporation (ward names Kasaba Bawada, Laxmi Vilas Palace, Circuit House are Kolhapur localities). Jan 2026 election: 20 multi-member prabhags, 81 seats. Our SBM layer has the 81 single-member wards of the 2015 scheme (records Jan 2022); numbers 1 to 81 are not the 2026 prabhag numbers. Display name "Kmc" should read Kolhapur. No mapping from source.')

generic('ambarnath','Ambernath',
 {'title':'Ambernath Municipal Council general election Dec 2025: 59 seats, panel (two-member prabhag) system','url':'https://www.indiatvnews.com/maharashtra/thane-municipal-council-result-live-vote-counting-ambernath-kulgaon-badlapur-maharashtra-local-body-election-who-will-win-2025-12-21-1022626','date':'2025-12-21'},
 [{'title':'Ambarnath ward 15 BJP corporators (Navbharat Live): first election under panel system, earlier single-ward','url':'https://navbharatlive.com/maharashtra/thane/ambarnath-ward-15-bjp-corporators-development-agenda-1592182.html','status':'reported'}],
 None,59,
 'Ambernath is a municipal council, not a corporation. Dec 2025 election: 59 seats under the multi-member panel system (earlier elections single-ward); the official prabhag count was not found (reported sources only). Our SBM layer has 57 single-member named wards (records Jan 2022), i.e. the 2015 single-member scheme. No mapping from source.')

# ---------- not in our data ----------
for slug,city,oc,seats,src,note in [
 ('nagpur','Nagpur',38,151,{'title':'2026 Nagpur Municipal Corporation election (Wikipedia; 38 prabhags, four members each except prabhag 38)','url':'https://en.wikipedia.org/wiki/2026_Nagpur_Municipal_Corporation_election','date':'2026-01-16','status':'reported'},'Not in our data (no folder). 151 seats in 38 prabhags, Jan 2026.'),
 ('nashik','Nashik',31,122,{'title':'NMC announces new ward structure ahead of civic polls (Lokmat Times): 29 four-member and 2 three-member wards, 31 wards, 122 corporators','url':'https://www.lokmattimes.com/nashik/maharashtra-municipal-elections-2025-nmc-announces-new-ward-structure-ahead-of-civic-polls-a519','date':'2025','status':'reported'},'Not in our data (no folder). 122 seats in 31 prabhags, Jan 2026.')]:
    write(slug,{'city':city,'slug':slug,'checked':'2026-12-12','official_source':src,'official_count':oc,'official_seats':seats,'our_count':0,'same_delimitation':None,'scheme_note':note,'wards':{},'name_diffs':[]})
print('ok')
