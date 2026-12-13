import json, re
R='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/'
SRC='https://cag.gov.in/uploads/download_audit_report/2025/Appendicies-06981df9e1cf6c2.09173416.pdf'
AS_OF='2026-12-13'
d=json.load(open(R+'raw/spv_karnataka/parsed_stage1.json'))
SPV={'bengaluru':('Bengaluru','Bengaluru Smart City Limited'),'belagavi':('Belagavi','Belagavi Smart City Limited'),'davanagere':('Davanagere','Davanagere Smart City Limited'),'hubballi-dharwad':('Hubballi-Dharwad','Hubballi-Dharwad Smart City Limited'),'mangaluru':('Mangaluru','Mangaluru Smart City Limited'),'shivamogga':('Shivamogga','Shivamogga Smart City Limited'),'tumakuru':('Tumakuru','Tumakuru Smart City Limited')}
# Appendix 2.2 (verbatim from PDF text layer): project id, slug, title, awarded cost in crore
A22=[('KAR-BEN-067','bengaluru','LED Lighting for Vidhana Soudha, Vikas Soudha, MS Building and VV Towers',1.9),
('KAR-BEN-069','bengaluru',"Project Rashmi -Women's Space at Workplace",2),
('KAR-BEN-080','bengaluru','Completion of Mini Auditorium, Additional work and Interior work for Department of Women and Child Welfare',4.98),
('KAR-BEN-081','bengaluru','New Works for the Institutes of the Department of Women and Child Welfare',3.28),
('KAR-BEN-083','bengaluru','Construction of Day Care Centre Creche at MS Building',0.53),
('KAR-BEN-088','bengaluru','Implementation of Digital Classrooms and Computer Labs in BBMP Schools and PU Colleges',6.46),
('KAR-BEN-092','bengaluru','Improvements and upgradation of Padarayanapura school in Chamarajpete',1.98),
('KAR-BEN-093','bengaluru','Improvement and upgradation of Cleave Land school in Pulakeshinagara',3.58),
('KAR-BEN-096','bengaluru','Implementation of smart digital classroom at BBMP Anganawadi Kendras',4.46),
('KAR-BEN-097','bengaluru','Setting up Genomic lab at Kidwai campus',13),
('KAR-MAN-173','mangaluru','Construction of RCC Retaining Wall and Jackwell at headworks near Thumbe Vented Dam for Mangaluru City Water Supply',10.5),
('KAR-HUB-034','hubballi-dharwad','ICT Package-1 Integrated Command Control Centre and Smart Solid Waste Management',43.93),
('KAR-HUB-036','hubballi-dharwad','Electric Crematorium',2.59),
('KAR-HUB-049','hubballi-dharwad','Design, develop and support an augmented reality-based application to arrest Billboard revenue loss in HDMC',0.73),
('KAR-HUB-051','hubballi-dharwad','ICCC Building- Civil Interior',4.71),
('KAR-HUB-053','hubballi-dharwad','Smart Healthcare',3.05),
('KAR-HUB-058','hubballi-dharwad','ICCC Building - Services',3.19),
('KAR-HUB-067','hubballi-dharwad','Chittaguppi Hospital Upgradation',23.57),
('KAR-HUB-076','hubballi-dharwad','MSI - Centralized Data Centre at KMDS',12.2),
('KAR-HUB-087','hubballi-dharwad','Design, Supply, installation, erection, testing and commissioning of digital display board including operation and maintenance for 5 years for Hubballi-Dharwad smart city',4.6),
('KAR-HUB-105','hubballi-dharwad','Supply and Installation of CCTV poles',0.41),
('KAR-HUB-113','hubballi-dharwad','Supply and Installation of RFID readers',0.98),
('KAR-HUB-114','hubballi-dharwad','Supply and installation of GPS trackers',0.04),
('KAR-HUB-116','hubballi-dharwad','Design and Construction of entrance gate at KIMS',0.31),
('KAR-HUB-117','hubballi-dharwad','Procurement of Solar Butterfly grid',0.05),
('KAR-BEL-026','belagavi','Construction of 30 bed Maternity Hospital at Vantamuri, Up-gradation of Primary Health Centres',2.39),
('KAR-BEL-075','belagavi','Trauma Centre at Dharamnath Circle',1.38),
('KAR-BEL-085','belagavi','Mohalla Clinics',1.84),
('KAR-BEL-086','belagavi','Smart Classroom',3.32),
('KAR-BEL-123','belagavi','Smart Classroom Phase II',1.35),
('KAR-BEL-201','belagavi','Trauma Centre Part -B',1.15),
('KAR-BEL-230','belagavi','Development of Anganawadi at Belagavi.Part-A',2.25),
('KAR-BEL-236','belagavi','Providing basic facility and upgrading infrastructure to the newly developed Smart Schools in Belagavi City.',3.83),
('KAR-BEL-237','belagavi','Up-gradation of Govt Library into Hi-tech Digital Library Phase-I',1.22),
('KAR-BEL-258','belagavi','Smart Classroom Phase-IV',4.01),
('KAR-BEL-265','belagavi','Improvement of BIMS hospital',1.32),
('KAR-BEL-271','belagavi','Development of Anganwadi Part B',0.74),
('KAR-BEL-272','belagavi','Kids zone at Ravindra Koushik e- library in Belagavi City',2.2),
('KAR-SHI-155','shivamogga','Procurement of Patrolling Bikes to Police for emergency Response in Shivamogga',0.3)]
# Appendix 3.1 PPP projects (cost in crore as published)
PPP={'belagavi':[('Public Bicycle Sharing Services',4.90),('Energy Efficiency-LED Street Lighting',63.91),('Multi-Level Car Parking at First Rly gate opposite Kalamandir',8.00),('Multi Utility Facility Centres at Mahantesh Nagar',29.00),('Multi-Level Car Parking at Bapat Galli',7.00),('Multi Utility Facility Centres at Dharmanath Circle',98.25)],
'davanagere':[('Development, operating and maintenance of Smart Bus Q Shelters at 52 locations in Davanagere city on PPP mode at Davanagere phase 1',3.53),('Selection of Developer to Design, Finance, Manufacture, Supply, Install, Test, Commission, Operate and Maintain for Roof top Solar PV systems for 25 years on Tarriff basis on selected Eight Government Buildings.',2.21),('Public Bicycle Sharing System',9.99),('LED street lights',23.64),('Development, operating and maintenance of Smart Bus Q Shelters at 52 locations in Davanagere city on PPP mode at Davanagere phase 2',4.50)],
'hubballi-dharwad':[('Smart Parking Tower (Multi Level Car Parking) SCM Funded Rs 10Cr',50)],
'mangaluru':[('Installation of Rooftop Solar on Government Buildings in ABD area - Phase 1',7.08),('Development of MLCP with retail space near Hampanakatta Junction',79.05),('Conversion of Street Lights to LED',62.63),('Redevelopment of Central Market along with Fish Market',114.03)],
'shivamogga':[('Conversion of normal street light to LED street light system',31.69),('Public Bike Sharing(3.19 crore SCM+1.24 crore PPP)',1.24),('Solar on Canal top (Tunga high level canal)',140.1)],
'tumakuru':[('Piped Natural Gas Supply',100.00),('Street-lighting control system',74.75),('Public Bicycle Sharing',4.32),('Development of Smart Bus Shelter (Bus Q Shelter)',5.00),('Roof Top Solar Panels - Govt. Buildings and Industries',8.23),('Multi utility Mall with Multi level car parking',60.00),('Implementation and Maintenance of Floating Solar plant at Bugudanhalli water tank/reservoir in Tumakuru',98.00)]}
def cl(s): return re.sub(r'\s+',' ',s.replace('–','-').replace('—','-').replace('’',"'")).strip()
def key(s): return re.sub(r'[^a-z0-9]','',s.lower())
def crore(x): return round(x*1e7)
for slug,(city,spv) in SPV.items():
    P=[]
    for r in d['a11'][slug]:
        P.append({'title':cl(r['title']),'sector':r['sector'],'cost_rs':None,'status':r['status'],'agency':spv,'contractor':None,'start':None,'completion':None,'source':SRC,'as_of':AS_OF,'_ref':'CAG Appendix 1.1(a) ongoing / 1.1(b) completed, projects selected for test check'})
    for pid,s,t,c in A22:
        if s!=slug: continue
        m=[p for p in P if key(p['title'])==key(t)]
        if m: m[0]['cost_rs']=crore(c); m[0]['project_id']=pid; m[0]['_ref']+='; awarded cost from Appendix 2.2'
        else: P.append({'title':cl(t),'sector':None,'cost_rs':crore(c),'status':None,'agency':spv,'contractor':None,'start':None,'completion':None,'source':SRC,'as_of':AS_OF,'project_id':pid,'_ref':'CAG Appendix 2.2 (projects not aligned with SCP goals), awarded cost'})
    for t,c in PPP.get(slug,[]):
        P.append({'title':cl(t),'sector':None,'cost_rs':crore(c),'status':None,'agency':spv,'contractor':None,'start':None,'completion':None,'source':SRC,'as_of':AS_OF,'_ref':'CAG Appendix 3.1 (PPP projects), cost in crore as published'})
    for p in P: p['ref']=p.pop('_ref')
    out={'city':city,'slug':slug,'st_abbr':'KA','spv':spv,'spv_url':None,'projects':P,
     'source_urls':[SRC,'https://cag.gov.in/uploads/download_audit_report/2025/Chapter-4---Implemention-of-Projects-and-Monitoring-06981df9e14b034.71900044.pdf'],
     'note':'Rows from the CAG performance audit of Smart Cities Mission in Karnataka (2025 report, appendices): test-check sample of ongoing/completed projects, Appendix 2.2 awarded costs and Appendix 3.1 PPP costs. Not the full SPV project list; SPV website not used (domain did not resolve or not checked within time). as_of is the fetch date since the appendix states no data date.'}
    fn=R+'spv/'+slug+'.json'
    import os
    if slug=='shivamogga' or slug=='tumakuru' or True:
        json.dump(out,open(fn,'w'),indent=1,ensure_ascii=False)
    print(slug,len(P),sum(1 for p in P if p['cost_rs']))
