import re,html,json,glob,collections,sys,os
R=sys.argv[1]; OUT=sys.argv[2]
P=lambda f: os.path.join(R,f)
items=[]
def add(**k):
    k.setdefault('type','govt_partner'); k['source']=k['link']; k['status']='official'; items.append(k)

# 1. JJM KRCs from training portal
CITY={'new delhi':'Delhi','delhi':'Delhi','newdelhi':'Delhi','mumbai':'Maharashtra','ernakulam':'Kerala','ernakulum':'Kerala','thiruvananthapuram':'Kerala',
'dehradun':'Uttarakhand','nainital':'Uttarakhand','lucknow':'Uttar Pradesh','allahabad':'Uttar Pradesh','hyderabad':'Telangana','patna':'Bihar',
'bangalore':'Karnataka','bengaluru':'Karnataka','chandigarh':'Chandigarh','shimla':'Himachal Pradesh','ahmedabad':'Gujarat','gandhinagar':'Gujarat',
'bhopal':'Madhya Pradesh','dhanbad':'Jharkhand','tiruchirappalli':'Tamil Nadu','kolhapur':'Maharashtra','kolkatta':'West Bengal'}
ST={'jharkhand':'Jharkhand','rajasthan':'Rajasthan','gujarat':'Gujarat','gujrat':'Gujarat','maharashtra':'Maharashtra','madhya pradesh':'Madhya Pradesh','mp':'Madhya Pradesh',
'uttarakhand':'Uttarakhand','uttarakhnad':'Uttarakhand','assam':'Assam','uttar pradesh':'Uttar Pradesh','up':'Uttar Pradesh','haryana':'Haryana','himachal pradesh':'Himachal Pradesh',
'karnataka':'Karnataka','kerala':'Kerala','west bengal':'West Bengal','telangana':'Telangana','meghalaya':'Meghalaya'}
def hq(name):
    parts=[p.strip().lower().rstrip('.') for p in name.split(',')]
    for p in reversed(parts):
        if p in ST: return ST[p]
        if p in CITY: return CITY[p]
        for c,s in CITY.items():
            if p.endswith(c): return s
    return None
krc=collections.defaultdict(lambda:{'lv':set(),'yrs':[]})
for f in glob.glob(P('krc_cal_all_p*.json')):
    for r in json.load(open(f))['Result']:
        n=re.sub(r'\s+',' ',r['KRCName']).strip()
        if n=='NJJM-KRC': continue
        krc[n]['lv'].add((r.get('TrainingLevel') or '').strip())
        m=re.search(r'(\d{4})',str(r.get('FormDate') or ''))
        if m: krc[n]['yrs'].append(int(m.group(1)))
for n,v in sorted(krc.items()):
    lv=sorted(l for l in v['lv'] if l)
    lvs='; '.join(re.sub(r'.*\((Level \d)\).*',r'\1',l) for l in lv)
    add(level='national',st=hq(n),district=None,org=n,scheme='JJM KRC',
        what=f"Key Resource Centre listed on the National JJM training portal running capacity building programmes ({lvs or 'level not stated'}); state shown is HQ location",
        year=max(v['yrs']) if v['yrs'] else None,link='https://ejalshakti.gov.in/KRC/Home/TrainingCalendar')

# 2. UP JJM ISAs district-wise
UPI='https://jjm.up.gov.in/A_ISA/ISA_Active_Details_District_Wise'
for d,a in json.load(open(P('up_isa_pairs.json'))):
    add(level='district',st='Uttar Pradesh',district=d,org=re.sub(r'\s+',' ',a).strip(),scheme='JJM ISA',
        what='Implementation Support Agency active in this district under JJM Uttar Pradesh, shown with uploaded field activity on the state portal',year=2026,link=UPI)

# 3. UP JJM works agencies district-wise
UPA='https://jjm.up.gov.in/IMISReport/DistrictWiseAgencyDetails'
for d,a in json.load(open(P('up_agency_pairs.json'))):
    add(level='district',st='Uttar Pradesh',district=d,org=re.sub(r'\s+',' ',a).strip(),scheme='JJM UP works agency',
        what='Executing agency (state utility or contractor/JV) responsible for tap connection works in this district per JJM Uttar Pradesh portal',year=2026,link=UPA)

# 4. MDWS 2014 CSR empanelled NGOs (OCR of scanned official PDF, names hand-cleaned)
CSR=['Sulabh International Social Service Organisation','Plan India','BAIF Development Research Foundation','Himalayan Institute Hospital Trust','Bhoruka Charitable Trust',
'Gram Vikas','BYPASS Sansthan','Gramin Vikas Trust','The Energy and Resources Institute','Support for Implementation and Research (SIR)','Centre for Environment Education',
'All India Institute of Local Self Government','Arpan Sewa Sansthan','Socio Economic Unit Foundation','Manthan Gramin evam Samaj Sewa Samiti','M.R. Morarka GDC Rural Research Foundation',
'Citizens Foundation','Tulsi Shiksha Samiti','SATYA Foundation (Institute of Social Work Management and Research)','Aga Khan Rural Support Programme (India)','Ambuja Cement Foundation',
'Development Alternatives','Administrative Staff College of India','Humana People to People India','Nirmal Foundation','Self Development Institute',
'International Academy of Environmental Sanitation and Public Health (IAESPH)','M.G.S.A. Resource Centre','Indian Grameen Services (IGS-BASIX)','Keshrichand Puran Chand Sethi Charitable Trust',
'ACIL Navsarjan Rural Development Foundation','Ashwamegh Gramin Panlot Kshetra Vikas Va Shaikshanik Sanstha (AGVSS)','AFPRO (Action for Food Production)']
CSRST=['Delhi','Delhi','Delhi','Uttarakhand','Rajasthan','Odisha','Madhya Pradesh','Uttar Pradesh','Delhi','Uttar Pradesh','Gujarat','Maharashtra','Rajasthan','Kerala','Madhya Pradesh','Rajasthan',
'Jharkhand','Rajasthan','Rajasthan','Gujarat','Maharashtra','Delhi','Telangana','Delhi','Gujarat','Rajasthan','Delhi','Madhya Pradesh','West Bengal','Haryana','Gujarat','Maharashtra','Delhi']
assert len(CSR)==33==len(CSRST)
for n,s in zip(CSR,CSRST):
    add(level='national',st=s,district=None,org=n,scheme='SBM-G/MDWS CSR empanelled NGO',
        what='Empanelled by Ministry of Drinking Water and Sanitation (2014) to implement CSR rural water and sanitation projects for companies; state shown is HQ address',
        year=2014,link='https://swachhbharatmission.ddws.gov.in/sites/default/files/home-header-attachment/Empanelled_List_of_NGOs.pdf')

# 5. JJM IMIS self-registered organisations (Format 3)
s=open(P('ejal_orgs_reg.html'),errors='ignore').read()
REG='https://ejalshakti.gov.in/JJM/JJM/public/Reports/Rep_Organizations_registered.aspx'
seen=set()
for r in re.findall(r'(?s)<tr[^>]*>(.*?)</tr>',s)[1:]:
    c=[html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))).strip() for x in re.findall(r'(?s)<td[^>]*>(.*?)</td>',r)]
    if len(c)<5 or not c[0].isdigit(): continue
    org=c[1]; loc=c[4]
    stn,_,dn=loc.partition(' - ')
    stn=stn.title().replace(' And ',' and ') if stn else None
    k=(org.lower(),loc.lower())
    if k in seen: continue
    seen.add(k)
    add(level='district' if dn else 'state',st=stn,district=dn.title() if dn else None,org=org,scheme='JJM registered organisation',
        what='Self-registered on JJM IMIS as an organisation willing to support the mission in this location; registration only, not an engagement',year=None,link=REG)

# 6. SBM-U partners (logo files on official partners page)
for n in ['UNIDO','UNICEF','International Finance Corporation (IFC)','GIZ','Bill and Melinda Gates Foundation','Agence Francaise de Developpement (AFD)','Asian Development Bank']:
    add(level='national',st=None,district=None,org=n,scheme='SBM-U partner',
        what='Shown as a partner of Swachh Bharat Mission Urban on its official partners page (identified from logo images)',year=None,link='https://sbmurban.org/our-partners')

for i in items:
    for k in ('org','district','st','what'):
        if isinstance(i.get(k),str): i[k]=re.sub(r'\s*[\u2013\u2014]\s*',' - ',i[k])
txt=json.dumps(items,ensure_ascii=False,indent=1)
assert '—' not in txt and '–' not in txt
assert not re.search(r'@|\b\d{10}\b',txt), 'contact leak'
open(OUT,'w').write(txt)
c=collections.Counter((i['scheme'],i['level']) for i in items)
for k,v in sorted(c.items()): print(k,v)
print('total',len(items))
for sc in set(i['scheme'] for i in items):
    sub=[i for i in items if i['scheme']==sc]
    print(sc,'states',len({i['st'] for i in sub if i['st']}),'districts',len({(i['st'],i['district']) for i in sub if i['district']}))
print('no-HQ KRCs',[i['org'] for i in items if i['scheme']=='JJM KRC' and not i['st']])
