import sys,json;sys.path.insert(0,'.');import up_match as U
SRC_URL='https://sec.up.nic.in/site/NewWinnerList2023.aspx'
CITY={'lucknow':('Lucknow','लखनऊ'),'kanpur':('Kanpur','कानपुर'),'ghaziabad':('Ghaziabad','गाजियाबाद'),'agra':('Agra','आगरा'),'prayagraj':('Prayagraj','प्रयागराज'),'varanasi':('Varanasi','वाराणसी'),'meerut-city':('Meerut','मेरठ'),'aligarh':('Aligarh','अलीगढ'),'moradabad':('Moradabad','मुरादाबाद'),'mathura-vrindavan':('Mathura-Vrindavan','वृन्दावन-मथुरा'),'firozabad':('Firozabad','फिरोजाबाद'),'jhansi':('Jhansi','झांसी'),'ayodhya':('Ayodhya','अयोध्या'),'shahjahanpur':('Shahjahanpur','शाहजहॉपुर'),'loni':('Loni','लोनी'),'muzaffarnagar':('Muzaffarnagar','मुजफ्फरनगर')}
OV={
 'lucknow':{'44':(69,'renumbered',None),'41':(59,'renumbered','official 2023 name adds Nishantganj'),'27':(17,'not_in_official','merged in 2023 into official ward 17 Mahatma Gandhi-Vikramaditya'),'39':(25,'not_in_official','merged in 2023 into official ward 25 Babu Kunj Bihari-Omnagar'),'88':(98,'not_in_official','merged in 2023 into official ward 98 Nazarbagh-Yadunath Sanyal'),'101':(102,'not_in_official','Kalbe Abid I and II merged in 2023 into official ward 102 Maulana Kalbe Abid'),'110':(102,'not_in_official','Kalbe Abid I and II merged in 2023 into official ward 102 Maulana Kalbe Abid'),'74':(None,'not_in_official','no ward of this name in the 2023 list'),'98':(None,'not_in_official','no ward of this name in the 2023 list'),'100':(None,'not_in_official','no ward of this name (Ashrafabad) in the 2023 list')},
 'kanpur':{'14':(14,'same',None),'67':(67,'same',None),'109':(None,'unknown','our name Yashoda Nagar matches official 46 Yashoda Nagar Purv (id 46 absent from our layer); official 109 is Nazir Bagh; SBM label likely misplaced'),'16':(None,'unknown','official ward 16 is Juhi; our name Param Purwa not in 2023 list'),'40':(None,'unknown','official ward 40 is Vishnupuri; our name Azad Nagar not in 2023 list'),'45':(None,'unknown','official ward 45 is Vishwa Bank Barra; our name Barra Gaon not in 2023 list')},
 'ghaziabad':{'12':(12,'same',None),'29':(29,'same',None),'17':(None,'unknown','SBM name duplicates ward 28 (Rajeev Colony); official ward 17 is Sevanagar, Hindon Vihar'),'88':(None,'unknown','SBM name duplicates ward 83 (Shyam Park Extension); official ward 88 is Gandhinagar-Turabnagar')},
 'jhansi':{'44':(44,'same',None),'49':(49,'same',None),'51':(51,'same',None)},
 'prayagraj':{'0':(None,'not_in_official','ward 0 polygon is not an official ward')},
}
STATUS={'agra':'verified','firozabad':'verified','jhansi':'verified','prayagraj':'verified','kanpur':'corrected names','ghaziabad':'corrected names','lucknow':'layer outdated','varanasi':'layer outdated','aligarh':'layer outdated','ayodhya':'layer outdated','loni':'layer outdated','muzaffarnagar':'layer outdated','meerut-city':'corrected names','moradabad':'corrected names','mathura-vrindavan':'corrected names','shahjahanpur':'corrected names'}
SAME={'agra':True,'firozabad':True,'jhansi':True,'prayagraj':True,'kanpur':True,'ghaziabad':True,'lucknow':False,'varanasi':False,'aligarh':False,'ayodhya':False,'loni':False,'muzaffarnagar':False,'meerut-city':None,'moradabad':None,'mathura-vrindavan':None,'shahjahanpur':None}
NOTE={
 'lucknow':'Our SBM layer (records Jan 2022) carries the 2017 ward scheme and numbering. The 2022 delimitation used in the May 2023 election renumbered almost every ward, merged several old wards (Vikramaditya, Om Nagar, Yadunath Sanyal, Kalbe Abid I/II) and created wards in newly added areas (e.g. 1 Atal Bihari Vajpayee, 7 Lalji Tandon, 9 Kalyan Singh, 12 Khargapur Sarsawan, 14 Bharwara Malhaur, 22 Jankipuram III). Renumbered = same ward name found under a new number; boundaries may differ.',
 'kanpur':'Same 110-ward scheme and numbering as the 2023 election for 103 of our 109 polygons (id 46 absent, duplicate merged). Name spellings differ trivially; four ids carry names not in the 2023 list.',
 'ghaziabad':'Numbering and names match the 2023 list for 90 polygons. Our layer has 94 polygons: official wards 79, 81, 87, 98, 99, 100 (Indirapuram khands and Shipra Sun City) have no polygon; ids 17 and 88 carry names copied from wards 28 and 83.',
 'agra':'All 100 ids match the 2023 official ward numbers and names.',
 'prayagraj':'100 of our ids match the 2023 official numbers and names; extra polygon id 0 is not a ward.',
 'firozabad':'All 70 ids match the 2023 official numbers and names.',
 'jhansi':'All 60 ids match the 2023 official numbers and names.',
 'varanasi':'Our layer has 90 wards (the 2017 scheme) although SBM records are dated Nov 2024. The 2023 election used 100 wards after the boundary extension; numbering changed throughout. Renumbered matches are by name (automated transliteration match, score given), boundaries may differ; 32 official wards have no counterpart in our layer.',
 'aligarh':'Our layer has 80 wards (2017 scheme); the 2023 election used 90 wards, renumbered. Renumbered matches are by name (automated transliteration match, score given).',
 'ayodhya':'Same count (60) but the 2023 delimitation renamed most wards (many after personalities) and renumbered the rest; our layer carries 2017 names. 24 names found under new numbers, 35 not found.',
 'loni':'Loni is a Nagar Palika Parishad. Same count (55) but the 2023 list is renumbered and several wards merged or renamed relative to our SBM layer (Jan 2022).',
 'muzaffarnagar':'Muzaffarnagar is a Nagar Palika Parishad. Our layer has 50 wards; the 2023 election used 55, renumbered.',
 'meerut-city':'Our layer has no ward names (placeholder M_Ward). Count matches the 2023 list (90). Official names are given at the same number but boundary identity is unverified.',
 'moradabad':'Our layer has no ward names. Count matches the 2023 list (70). Official names given at the same number; boundary identity unverified.',
 'mathura-vrindavan':'Our layer has no ward names. Count matches the 2023 list (70). Official names given at the same number; boundary identity unverified.',
 'shahjahanpur':'Our layer has no ward names. Count matches the 2023 list (60). Official names given at the same number; boundary identity unverified.',
}
lines=[]
for slug,(city,body) in CITY.items():
    r=U.run(slug,body,'','','');off=r['off'];res=r['res']
    for oid,(no,m,note) in OV.get(slug,{}).items():
        e=res[oid];e['official_no']=no;e['official_name']=off.get(no) if no else None;e['match']=m
        e.pop('name_match_score',None)
        if note: e['note']=note
        else: e.pop('note',None)
        if m=='same': e.pop('official_name_at_our_no',None)
    for e in res.values():
        if e['match']=='not_in_official' and e.get('official_no'): e['merged_into_official_no']=e.pop('official_no');e['official_no']=None;e['merged_into_official_name']=e.pop('official_name');e['official_name']=None
    used={e['official_no'] for e in res.values() if e['official_no'] and e['match'] in('same','renumbered')}
    diffs=[dict(our_id=k,**{kk:v for kk,v in e.items() if kk!='match'},match=e['match']) for k,e in res.items() if e['match']!='same']
    out={'city':city,'slug':slug,
      'official_source':{'title':'State Election Commission Uttar Pradesh: Nagar Nikay Samanya Nirvachan 2023, declared results (winner list, ward number and ward name), post: Nagar Nigam Parshad' if slug not in('loni','muzaffarnagar') else 'State Election Commission Uttar Pradesh: Nagar Nikay Samanya Nirvachan 2023, declared results (winner list), post: Nagar Palika Parishad Sadasya','url':SRC_URL,'date':'2023-05-13 (results declared); fetched 2026-12-12'},
      'official_count':len(off),'our_count':len(r['w']),'same_delimitation':SAME[slug],'status':STATUS[slug],
      'year_in_force':'2023 (delimitation used for the 4/11 May 2023 ULB general election; next general election due 2028)',
      'scheme_note':NOTE[slug],
      'summary':{'same':sum(e['match']=='same' for e in res.values()),'renumbered':sum(e['match']=='renumbered' for e in res.values()),'not_in_official':sum(e['match']=='not_in_official' for e in res.values()),'unknown':sum(e['match']=='unknown' for e in res.values())},
      'official_wards_without_our_polygon':{str(k):off[k] for k in sorted(set(off)-used)} if SAME[slug] is not None else 'not assessed (our layer unnamed; ids assumed to follow official numbering)',
      'official_wards':{str(k):off[k] for k in sorted(off)},
      'wards':res,'name_diffs':diffs,
      'method':'Official ward number and name parsed from the SEC UP 2023 winner list (one row per ward; ward column only, no candidate data kept). Our English SBM names matched to the Devanagari official names by consonant-skeleton transliteration with one-to-one assignment, then manually reviewed for the largest cities; overrides noted per ward.'}
    s=json.dumps(out,ensure_ascii=False,indent=1)
    assert '–' not in s and '—' not in s
    open(U.ROOT+f'national/wardcheck/{slug}.json','w').write(s)
    print(slug,STATUS[slug],len(off),len(r['w']),SAME[slug],out['summary'])
