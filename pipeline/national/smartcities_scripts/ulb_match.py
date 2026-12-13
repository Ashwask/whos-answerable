import json,re,os,sys
B=sys.argv[1]
cities=json.load(open(B+'/smartcities/cities.json'))
ALIAS={'Bengaluru':['bruhat bengaluru','bengaluru'],'Hubballi-Dharwad':['hubli','hubballi'],'Kalyan-Dombivali':['kalyan'],'Pimpri-Chinchwad':['pimpri chinchwad','pimpri-chinchwad','chinchwad'],
'Greater Warangal':['warangal'],'Prayagraj':['prayagraj','allahabad'],'Aurangabad':['sambhajinagar','aurangabad'],'Thiruvananthapuram':['thiruvananthapuram','trivandrum'],
'Mangaluru':['mangaluru','mangalore'],'Belagavi':['belagavi','belgaum'],'Shivamogga':['shivamogga','shimoga'],'Tumakuru':['tumakuru','tumkur'],'Davanagere':['davanagere','davangere'],
'Biharsharif':['bihar sharif','biharsharif'],'Tiruchirappalli':['tiruchirappalli','tiruchirapalli','trichy'],'Thoothukudi':['thoothukudi','tuticorin'],'Kochi':['kochi','cochin'],
'NDMC':['new delhi municipal'],'New Town Kolkata':['new town','nkda'],'Panaji':['panaji'],'Puducherry':['puducherry','pondicherry'],'Vadodara':['vadodara'],'Gurugram':['gurugram'],
'Kanpur':['kanpur nagar nigam','kanpur municipal','kanpur'],'Port Blair':['port blair','sri vijaya puram'],'Atal Nagar':['atal nagar','nava raipur'],'Amaravati':['amaravati'],
'Silvassa':['silvassa'],'Rourkela':['raurkela','rourkela'],'Ahmedabad':['amdavad','ahmedabad municipal','ahmedabad'],'Diu':['diu'],'Kavaratti':['kavaratti'],'Jammu':['jammu'],'Srinagar':['srinagar'],'Dharamshala':['dharamshala','dharamsala'],'Gangtok':['gangtok'],'Namchi':['namchi'],
'Udaipur':['udaipur'],'Bilaspur':['bilaspur'],'Raipur':['raipur'],'Salem':['salem'],'Erode':['erode'],'Vellore':['vellore'],'Madurai':['madurai'],'Chennai':['greater chennai','chennai'],'Coimbatore':['coimbatore'],
'Ludhiana':['ludhiana'],'Moradabad':['moradabad'],'Saharanpur':['saharanpur'],'Kakinada':['kakinada'],'Tirupati':['tirupati'],'Visakhapatnam':['visakhapatnam','greater visakhapatnam']}
def rank(u):
    t=(u.get('type') or '')+' '+u['name']
    return 0 if re.search('corporation|nagar nigam|mahanagara|palike|municipal corp',t,re.I) else (1 if re.search('council|municipal',t,re.I) else 2)
out={}
for c in cities:
    st=c['st_abbr']; st2='DN' if st=='DD' else st; f=B+'/urban_money/ulb_%s.json'%st2
    ulbs=json.load(open(f))['ulbs'] if os.path.exists(f) else []
    keys=ALIAS.get(c['city'],[c['city'].lower()])
    cand=[]
    for k in keys:
        cand=[u for u in ulbs if re.search(r'\b'+re.escape(k),u['name'].lower()) and 'cantt' not in u['name'].lower()]
        if cand: break
    cand.sort(key=lambda u:(rank(u),-(u.get('population') or 0)))
    if c['city']=='Bilaspur' : cand=[u for u in cand if u['st_name']=='Chhattisgarh' or st=='CG']
    u=cand[0] if cand else None
    out[c['city']]={'slug':c['slug'],'state_abbr':st,'cf_ulb_id':u['cf_ulb_id'] if u else None,'ulb':u.get('ulb') if u else None,'ulb_name':u['name'] if u else None,
        'match':('name' if len(cand)==1 else 'name, ranked by type then population') if u else 'none',
        'alternatives':[x['name'] for x in cand[1:4]],'source':u['source'] if u else None}
json.dump(out,open(B+'/smartcities/ulb_match.json','w'),indent=1,ensure_ascii=False)
for k,v in out.items(): print(k,'|',v['ulb_name'],'|',v['alternatives'][:2])
