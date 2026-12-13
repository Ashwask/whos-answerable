import duckdb, re, difflib
PQ='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/villages_raw/mgnrega.parquet'
def n(s):
    s=(s or '').upper().replace('&',' AND ')
    s=re.sub(r'\b(DISTRICT|DIST)\b','',s)
    return re.sub(r'[^A-Z0-9]','',s)
ST_ALIAS={'ANDAMANANDNICOBARISLANDS':'ANDAMANANDNICOBAR','AANDNISLANDS':'ANDAMANANDNICOBAR','ANDAMANNICOBAR':'ANDAMANANDNICOBAR',
 'THEDADRAANDNAGARHAVELIANDDAMANANDDIU':'DADRANAGARHAVELIDAMANANDDIU','DADRAANDNAGARHAVELIANDDAMANANDDIU':'DADRANAGARHAVELIDAMANANDDIU','DNHANDDD':'DADRANAGARHAVELIDAMANANDDIU',
 'DADRAANDNAGARHAVELI':'DADRANAGARHAVELIDAMANANDDIU','DAMANANDDIU':'DADRANAGARHAVELIDAMANANDDIU',
 'JAMMUANDKASHMIR':'JAMMUANDKASHMIR','ORISSA':'ODISHA','UTTARANCHAL':'UTTARAKHAND','PONDICHERRY':'PUDUCHERRY','NCTOFDELHI':'DELHI','THENCTOFDELHI':'DELHI','CHATTISGARH':'CHHATTISGARH','KERALAM':'KERALA','DANDNHAVELIANDDAMANANDDIU':'DADRANAGARHAVELIDAMANANDDIU'}
# district aliases: (state_norm, source_norm) -> lgd dtname norm ; filled after inspecting misses
A={'Dr BR Ambedkar Konaseema':'Konaseema','Dr. B.R. Ambedkar Konaseema':'Konaseema','Nellore':'Spsr Nellore','Sri Potti Sriramulu Nellore':'Spsr Nellore','Y S R Kadapa':'Y.S.R.','CUDDAPAH':'Y.S.R.','YSR Kadapa':'Y.S.R.','Ananthapuramu':'Anantapur',
'Kamrup Rural':'Kamrup','KAMRUP METROPOLITAN':'Kamrup Metro','N.C.Hills':'Dima Hasao','Nowgaon':'Nagaon','Sibsagar':'Sivasagar',
'Chapra(Saran)':'Saran','East Champaran':'Purbi Champaran','West Champaran':'Pashchim Champaran','SASARAM(ROHTAS)':'Rohtas',
'Kawardha':'Kabirdham','KAWARDHA(KABIRDHAM)':'Kabirdham','Koria':'Korea','KORIYA':'Korea','BASTAR(JAGDALPUR)':'Bastar','Balodabazar-Bhatapara':'Baloda Bazar','Balrampur-Ramanujganj':'Balrampur','Dakshin Bastar Dantewada':'Dantewada','Uttar Bastar Kanker':'Kanker',
'Dahod':'Dohad','Kutch':'Kachchh','Mehsana':'Mahesana','Gurgaon':'Gurugram','Mewat':'Nuh','Mohindergarh':'Mahendragarh',
'Pashchimi Singhbhum':'West Singhbhum','PASCHIM SINGHBHUM':'West Singhbhum','Purbi Singhbhum':'East Singhbum','East Singhbhum':'East Singhbum',
'Bangalore R':'Bengaluru Rural','Bangalore U':'Bengaluru Urban','Belgaum':'Belagavi','Bellary':'Ballari','Bijapur KA':'Vijayapura','Gulbarga':'Kalaburagi','Mysore':'Mysuru','Shimoga':'Shivamogga','MANGALORE(DAKSHINA KANNADA)':'Dakshina Kannada',
'Leh':'Leh Ladakh','Agar':'Agar Malwa','Hoshangabad':'Narmadapuram','Khandwa':'East Nimar','KHANDWA(EAST NIMAR)':'East Nimar','Khandwa (East Nimar)':'East Nimar','Khargone (West Nimar)':'Khargone','Narsimhapur':'Narsinghpur',
'Chhatrapati Sambhajinagar':'Aurangabad','Dharashiv':'Osmanabad','Ahilyanagar':'Ahmednagar','Siaha':'Saiha',
'Balasore':'Baleshwar','Keonjhar':'Kendujhar','Khurda':'Khordha','DEBAGARH':'Deogarh','Subarnapur':'Sonepur',
'Puducherry':'Pondicherry','Firozpur':'Ferozepur','Mohali':'S.A.S Nagar','Mukatsar':'Sri Muktsar Sahib','MUKTSAR':'Sri Muktsar Sahib','Nawashahar':'Shahid Bhagat Singh Nagar','Ropar':'Rupnagar','Anupgarh':'Anoopgarh',
'KANYAKUMARI(NAGERCOIL)':'Kanniyakumari','NILGIRIS(UDHAGAMANDALAM)':'The Nilgiris','THOOTHUKUDI':'Tuticorin','Thoothukkudi':'Tuticorin',
'Warangal Urban':'Hanumakonda','Warangal Rural':'Warangal','MEDCHAL':'Medchal Malkajgiri','YADADRI':'Yadadri Bhuvanagiri',
'Badaun':'Budaun','G.B. Nagar':'Gautam Buddha Nagar','J.B.F.Nagar':'Amroha','Lakhimpur-Kherii':'Kheri','LAKHIMPUR KHERI':'Kheri','S.K. Nagar':'Sant Kabeer Nagar','S.R. Nagar(Bhadohi)':'Bhadohi','Faizabad':'Ayodhya','Allahabad':'Prayagraj',
'Pauri':'Pauri Garhwal','Vijayapura(bijapur)':'Vijayapura','SANT RAVIDAS NAGAR':'Bhadohi','KADAPA':'Y.S.R.','Dhaulpur':'Dholpur','North Cachar Hills':'Dima Hasao','Bangalore Rural':'Bengaluru Rural','Bangalore Urban':'Bengaluru Urban','Bengaluru':'Bengaluru Urban','Tehri':'Tehri Garhwal',
'Dakshin Dinajpur':'Dinajpur Dakshin','DAKSHIN DINAJPUR':'Dinajpur Dakshin','Uttardinajpur':'Dinajpur Uttar','UTTAR DINAJPUR':'Dinajpur Uttar','North 24 Parganas':'24 Paraganas North','NORTH 24 PARAGANAS':'24 Paraganas North','South 24-Parganas':'24 Paraganas South','South 24 Parganas':'24 Paraganas South','SOUTH 24 PARAGANAS':'24 Paraganas South',
'Paschim Burdwan':'Paschim Bardhaman','Purba Burdwan':'Purba Bardhaman','Paschim Medinipur':'Medinipur West','Purba Medinipur':'Medinipur East','MIDNAPUR EAST':'Medinipur East','MIDNAPUR WEST':'Medinipur West','Cooch Behar':'Coochbehar',
'East':'Gangtok','North':'Mangan','South':'Namchi','West Sikkim':'Gyalshing','West':'Gyalshing','East Sikkim':'Gangtok','North Sikkim':'Mangan','South Sikkim':'Namchi'}
DT_ALIAS={n(k):n(v) for k,v in A.items()}
NOFUZZ=set()
class M:
    def __init__(s):
        rows=duckdb.connect().sql(f"select dist_lgd,dtname,stname,state_lgd from '{PQ}'").fetchall()
        s.rows=rows; s.by={}; s.stname={}
        for d,dt,st,sl in rows:
            if d is None: continue
            s.by.setdefault(n(st),{})[n(dt)]=(d,dt,st,sl); s.stname[sl]=st
    def st(s,name):
        k=n(name); k=ST_ALIAS.get(k,k); return k if k in s.by else None
    def match(s,state,dist,fuzzy=0.84):
        sk=s.st(state)
        if not sk: return None,'no_state'
        dk=n(dist); tbl=s.by[sk]
        if sk=='KARNATAKA' and dk=='BIJAPUR': dk='VIJAYAPURA'
        if dk not in tbl and DT_ALIAS.get(dk) in tbl: return tbl[DT_ALIAS[dk]],'alias'
        if dk in tbl: return tbl[dk],'exact'
        c=difflib.get_close_matches(dk,list(tbl),1,fuzzy)
        if c: return tbl[c[0]],'fuzzy'
        return None,'unmatched'
