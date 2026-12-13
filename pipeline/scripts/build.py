import json,sys,collections
base=sys.argv[1]
P=json.load(open(base+'/raw/parsed.json'))
W='https://en.wikipedia.org/wiki/'
ge={y:W+f'{y}_Indian_general_election_in_Karnataka' for y in ['2009','2014','2019','2024']}
eci_names={'Gulbarga':'Gulbarga (Kalaburagi)','Bijapur':'Bijapur (Vijayapura)','Belgaum':'Belgaum (Belagavi)','Bellary':'Bellary (Ballari)','Shimoga':'Shimoga (Shivamogga)','Mysore':'Mysore (Mysuru)','Tumkur':'Tumkur (Tumakuru)'}
pagefix={'Chikkballapur':'Chikballapur'}
byel={
 'Udupi Chikmagalur':[{'year':2012,'winner':'K. Jayaprakash Hegde','party':'INC','reason':'Vacancy after sitting MP D. V. Sadananda Gowda became Chief Minister (see page)'}],
 'Bangalore Rural':[{'year':2013,'winner':'D. K. Suresh','party':'INC'}],
 'Mandya':[{'year':2013,'winner':'Ramya','party':'INC'},{'year':2018,'winner':'L. R. Shivarame Gowda','party':'JD(S)'}],
 'Bellary':[{'year':2018,'winner':'V. S. Ugrappa','party':'INC'}],
 'Shimoga':[{'year':2018,'winner':'B. Y. Raghavendra','party':'BJP'}],
 'Belgaum':[{'year':2021,'winner':'Mangala Suresh Angadi','party':'BJP','reason':'Death of sitting MP Suresh Angadi (2020)'}],
}
seatnotes={
 'Mandya':'2019 winner Sumalatha Ambareesh was an Independent backed by BJP (BJP fielded no candidate); 2024 JD(S) win was as NDA ally of BJP.',
 'Hassan':'2019 JD(S) win was in pre-poll alliance with INC; 2024 INC win (Shreyas M. Patel) defeated JD(S) NDA candidate Prajwal Revanna. Karnataka HC declared Prajwal Revanna\'s 2019 election void (2023), per Wikipedia/Scroll; see notes.',
 'Kolar':'2024 JD(S) win as NDA ally of BJP; seat moved INC (2009, 2014) to BJP (2019) to JD(S) (2024).',
 'Bangalore Rural':'2009 JD(S) winner H. D. Kumaraswamy vacated seat; INC won 2013 by-election and held it in 2014 and 2019.',
 'Belgaum':'2019 winner Suresh Angadi died 2020; 2021 by-election won by BJP (Mangala Angadi).',
 'Bellary':'2009 BJP winner J. Shantha; Karnataka HC set aside her election (Deccan Herald, https://www.deccanherald.com/content/256167/hc-sets-aside-mp-shanthas.html; date and appeal outcome NF). 2018 by-election won by INC.',
 'Udupi Chikmagalur':'Bastion on general elections only; INC won the 2012 by-election.',
 'Shimoga':'2014 winner B. S. Yediyurappa resigned 2018; by-election held by BJP (B. Y. Raghavendra).',
}
rows=[];cnt=collections.Counter()
for n in range(1,29):
    n=str(n)
    seat=P['2009'][n][0]; seat=pagefix.get(seat,seat)
    r={'seat_no':int(n),'seat':eci_names.get(seat,seat)}
    parties=[]
    for y in ['2009','2014','2019','2024']:
        s,w,p=P[y][n]; r[y]={'winner':w,'party':p}; parties.append(p)
    top,c=collections.Counter(parties).most_common(1)[0]
    r['category']={4:'Bastion',3:'Strong'}.get(c,'Swinging')
    r['dominant_party']=top if c>=3 else None
    r['by_elections']=byel.get(seat,[])
    cur=P['2024'][n]
    r['current_mp']={'name':cur[1],'party':cur[2],'term_start':'2024-06-04','changed_since_june_2024':False,'basis':'Wikipedia constituency infobox (fetched 2026-12-11) lists same person as 2024 winner; no by-election or vacancy found in search'}
    if seat in seatnotes: r['note']=seatnotes[seat]
    pg=W+(seat.replace(' ','_'))+'_Lok_Sabha_constituency'
    r['sources']=[pg]+list(ge.values())
    rows.append(r);cnt[r['category']]+=1
segs=[
 ('Sarvagnanagar',('K. J. George','INC'),('K. J. George','INC'),('K. J. George','INC')),
 ('C. V. Raman Nagar (SC)',('S. Raghu','BJP'),('S. Raghu','BJP'),('S. Raghu','BJP')),
 ('Shivajinagar',('R. Roshan Baig','INC'),('R. Roshan Baig','INC'),('Rizwan Arshad','INC')),
 ('Shanti Nagar',('N. A. Haris','INC'),('N. A. Haris','INC'),('N. A. Haris','INC')),
 ('Gandhi Nagar',('Dinesh Gundu Rao','INC'),('Dinesh Gundu Rao','INC'),('Dinesh Gundu Rao','INC')),
 ('Rajaji Nagar',('S. Suresh Kumar','BJP'),('S. Suresh Kumar','BJP'),('S. Suresh Kumar','BJP')),
 ('Chamrajpet',('B. Z. Zameer Ahmed Khan','JD(S)'),('B. Z. Zameer Ahmed Khan','INC'),('B. Z. Zameer Ahmed Khan','INC')),
 ('Mahadevapura (SC)',('Arvind Limbavali','BJP'),('Arvind Limbavali','BJP'),('Manjula S.','BJP')),
]
seg_src=[W+'Bangalore_Central_Lok_Sabha_constituency']+[W+f'{y}_Karnataka_Legislative_Assembly_election' for y in (2013,2018,2023)]
bcs=[]
for s,a,b,c in segs:
    d={'segment':s,'2013':{'mla':a[0],'party':a[1]},'2018':{'mla':b[0],'party':b[1]},'2023':{'mla':c[0],'party':c[1]},'sources':seg_src}
    if s=='Shivajinagar':
        d['by_election']={'year':2019,'winner':'Rizwan Arshad','party':'INC','reason':'R. Roshan Baig disqualified by Speaker under Tenth Schedule w.e.f. 25 July 2019'}
        d['sources']=seg_src+[W+'Shivajinagar,_Karnataka_Assembly_constituency']
    if s=='Chamrajpet': d['note']='Same MLA, party switch JD(S) to INC between 2013 and 2018.'
    bcs.append(d)
news=[
 {'headline':"Kharge's son-in-law has spent 0 MPLAD funds, yet to propose any development work as Karnataka MP",'outlet':'ThePrint','date':'NF (page behind a browser check; not bypassed)','url':'https://theprint.in/politics/kharges-son-in-law-has-spent-0-mplad-funds-yet-to-propose-any-development-work-as-karnataka-mp/2828989','mp':'Radhakrishna Doddamani (Gulbarga/Kalaburagi, INC)','summary':'Per search-result excerpts only: ThePrint analysis found Radhakrishna the only one of 28 Karnataka MPs yet to allocate any money or submit any work proposal from MPLADS. Response reported: he said there were demands from various quarters and he would prioritise government schools in Kalaburagi district. BJP MLC C. T. Ravi called his record "zero achievement". Full text not read.'},
 {'headline':'Bengaluru Netas Under Fire: Report Cards Reveal Shocking Asset Spikes','outlet':'News Karnataka','date':'2025-06-15','url':'https://newskarnataka.com/bengaluru/bengaluru-netas-under-fire-report-cards-reveal-shocking-asset-spikes/15062025/','mp':'P. C. Mohan (Bangalore Central, BJP); also C. N. Manjunath','summary':'CIVIC Bangalore "Namma Neta Namma Review" report card: P. C. Mohan had allocated only Rs 47 lakh of Rs 5 crore available in the current term (lowest among Bengaluru MPs reviewed); C. N. Manjunath highest at Rs 6.3 crore. No MP response quoted.'},
 {'headline':'Karnataka non-profit releases report cards for MPs and MLAs','outlet':'Deccan Herald','date':'NF (site returned 403)','url':'https://www.deccanherald.com/india/karnataka/karnataka-non-profit-releases-report-cards-for-mps-and-mlas-3586439','mp':'Bengaluru MPs incl. P. C. Mohan','summary':'Same CIVIC Bangalore report card, per search excerpt. Full text not read; MP response NF.'},
 {'headline':'One Year Later: What Has Changed In Belagavi MP Jagadish Shettar\'s MPLADS Spending?','outlet':'All About Belgaum (Uday Kinjawadekar)','date':'2026-06-29','url':'https://allaboutbelgaum.com/news/one-year-later-what-has-changed-in-belagavi-mp-jagadish-shettars-mplads-spending/','mp':'Jagadish Shettar (Belgaum, BJP)','summary':'79 recommended works worth Rs 9.80 crore per MPLADS portal, unchanged count since a November 2025 analysis; about 90% of recommended spend rural. Completion not quantified. No statement from Shettar or his office; article says pace of execution is the test. A reader comment (not official) blames bureaucracy.'},
 {'headline':'13 Karnataka MPs recommend 60% devpt funds for building community halls','outlet':'Deccan Herald','date':'NF (site returned 403)','url':'https://www.deccanherald.com/india/karnataka/13-karnataka-mps-recommend-60-devpt-funds-for-building-community-halls-3696869','mp':'Ramesh Jigajinagi (Bijapur), Jagadish Shettar (Belgaum), Pralhad Joshi, H. D. Kumaraswamy, P. C. Gaddigoudar and others','summary':'Per search excerpts: 13 of 28 Karnataka MPs recommended over 60% of MPLADS funds for community halls and bus shelters; of 2,449 recommended works about 1,130 are community halls. Jigajinagi and Gaddigoudar among highest recommenders, over 90% to community halls. Full text and MP responses NF.'},
 {'headline':'Karnataka among slowest in MPLADS fund use','outlet':'The New Indian Express (Magzter e-paper listing)','date':'2025-08-22 (per search snippet; not opened)','url':'https://www.magzter.com/en/stories/newspaper/The-New-Indian-Express-Mangaluru/KARNATAKA-AMONG-SLOWEST-IN-MPLADS-FUND-USE','mp':'All Karnataka MPs','summary':'Per search snippet: 23 of 28 Karnataka LS constituencies had utilisation below 60%, citing a Lok Sabha reply (Unstarred Q 4517, 20 Aug 2025; eparlib PDF could not be reached). Paywalled e-paper not opened.'},
]
notes=[
 'Category rule: count of the most frequent winning party across 2009, 2014, 2019, 2024 general elections. Bastion 4/4, Strong 3/4, Swinging 2/4 or less. By-elections excluded from category. Category counts: '+json.dumps(dict(cnt)),
 'Alliance caveat 2019: JD(S) and INC fought in pre-poll alliance (seat sharing); JD(S) won only Hassan, INC only Bangalore Rural. Mandya 2019 Independent Sumalatha Ambareesh was BJP-backed.',
 'Alliance caveat 2024: JD(S) contested 3 seats (Hassan, Mandya, Kolar) as NDA ally of BJP; won Mandya and Kolar. A party-level Bastion/Strong label under-reads NDA continuity in Kolar and over-reads change in Mandya.',
 'Party used is the label on the winner; Bangalore Rural 2009 JD(S) then INC 2014/2019 (plus 2013 by-election) then BJP 2024 (C. N. Manjunath).',
 'Current MP check: all 28 Wikipedia constituency infoboxes (fetched 2026-12-11) name the 2024 winner. Web search found no Lok Sabha vacancy or by-election in Karnataka 2025-2026. A BJP petition to the ECI to disqualify Bellary MP E. Tukaram (Deccan Herald, https://www.deccanherald.com/amp/story/india%2Fkarnataka%2Fbjp-seeks-disqualification-of-bellary-mp-tukaram-3243729) was found; outcome NF. Term start for all: 2024-06-04 (result date). Oath dates NF.',
 'Prajwal Revanna (Hassan 2019) election declared void by Karnataka HC (Scroll: https://scroll.in/latest/1055284/election-of-sole-jd-s-lok-sabha-mp-from-karnataka-declared-void-by-high-court); subsequent Supreme Court status NF in this research. Kept as JD(S) 2019 winner.',
 'MPLADS dashboard context (third-party, not news): JanWatchdog (https://www.janwatchdog.in/mplads/karnataka), citing MoSPI MPLADS dashboard as of 5 Dec 2026, share of available funds paid out: P. C. Mohan 6.4% (Rs 1.04 cr of 16.32 cr, lowest in Karnataka), Radhakrishna 7.6% (1.12 of 14.70), Jagadish Shettar 12.3% (1.81 of 14.70), Ramesh Jigajinagi 12.6% (3.39 of 26.95; larger pool likely includes carry-over, unverified). Karnataka total 31.2% (135.63 of 434.59 cr). Paid-out share lags works sanctioned, so low share is not proof of non-use.',
 'No MP or office response found for P. C. Mohan or Ramesh Jigajinagi on low spending (NF). Radhakrishna response known only via search excerpt of ThePrint. Shettar: no response in the article.',
 'Not read due to blocks (not bypassed): ThePrint (browser check), Deccan Herald (403), eparlib.sansad.in (connection refused), Magzter (paywall).',
 'Seat names follow Wikipedia/ECI older spellings (e.g. Gulbarga, Bijapur, Belgaum) with current names in brackets.',
]
out={'generated':'2026-12-11','lok_sabha':rows,'bangalore_central_segments':bcs,'mplads_news':news,'notes':notes}
json.dump(out,open(base+'/seat_history.json','w'),indent=1,ensure_ascii=False)
print(cnt)
for r in rows: print(r['seat_no'],r['seat'],r['category'],[r[y]['party'] for y in ['2009','2014','2019','2024']])
