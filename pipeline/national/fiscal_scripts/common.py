import difflib, json, hashlib, re
STATES = [  # abbr, lgd, name
("AN",35,"Andaman and Nicobar Islands"),("AP",28,"Andhra Pradesh"),("AR",12,"Arunachal Pradesh"),("AS",18,"Assam"),
("BR",10,"Bihar"),("CH",4,"Chandigarh"),("CG",22,"Chhattisgarh"),("DN",38,"Dadra and Nagar Haveli and Daman and Diu"),
("DL",7,"Delhi"),("GA",30,"Goa"),("GJ",24,"Gujarat"),("HR",6,"Haryana"),("HP",2,"Himachal Pradesh"),
("JK",1,"Jammu and Kashmir"),("JH",20,"Jharkhand"),("KA",29,"Karnataka"),("KL",32,"Kerala"),("LA",37,"Ladakh"),
("LD",31,"Lakshadweep"),("MP",23,"Madhya Pradesh"),("MH",27,"Maharashtra"),("MN",14,"Manipur"),("ML",17,"Meghalaya"),
("MZ",15,"Mizoram"),("NL",13,"Nagaland"),("OD",21,"Odisha"),("PY",34,"Puducherry"),("PB",3,"Punjab"),
("RJ",8,"Rajasthan"),("SK",11,"Sikkim"),("TN",33,"Tamil Nadu"),("TS",36,"Telangana"),("TR",16,"Tripura"),
("UP",9,"Uttar Pradesh"),("UK",5,"Uttarakhand"),("WB",19,"West Bengal")]
BY_ABBR={a:(l,n) for a,l,n in STATES}
BY_LGD={l:a for a,l,n in STATES}
ALIASES={"orissa":"OD","chattisgarh":"CG","chhatisgarh":"CG","uttaranchal":"UK","pondicherry":"PY","nct of delhi":"DL",
 "jammu & kashmir":"JK","andaman & nicobar islands":"AN","dadra & nagar haveli":"DN","daman & diu":"DN","dadra and nagar haveli":"DN","daman and diu":"DN",
 "the dadra and nagar haveli and daman and diu":"DN","a & n islands":"AN","telengana":"TS","tamilnadu":"TN"}
_names={n.lower():a for a,l,n in STATES}
def abbr(name, cutoff=0.75):
    if name is None: return None
    s=re.sub(r'[^a-z& ]','',name.lower()).strip()
    s=re.sub(r'\s+',' ',s)
    if s in _names: return _names[s]
    if s in ALIASES: return ALIASES[s]
    s2=s.replace('&','and')
    if s2 in _names: return _names[s2]
    m=difflib.get_close_matches(s2,list(_names)+list(ALIASES),n=1,cutoff=cutoff)
    if m: return _names.get(m[0]) or ALIASES.get(m[0])
    return None
def sha256(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def num(s):
    s=str(s).replace(',','').strip()
    if s in ('','-','NA','N.A.','nil','Nil'): return None
    try: return float(s) if '.' in s else int(s)
    except ValueError: return None
def dump(obj,path):
    txt=json.dumps(obj,ensure_ascii=False,separators=(',',':'))
    txt=txt.replace('—','-').replace('–','-')
    open(path,'w').write(txt)
