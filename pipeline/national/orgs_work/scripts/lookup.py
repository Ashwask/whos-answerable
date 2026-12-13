import json, re, unicodedata
B="/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/"
def norm(s):
    s=unicodedata.normalize("NFKD",s or "").encode("ascii","ignore").decode().lower()
    s=s.replace("&","and")
    s=re.sub(r"\b(district|dist|the)\b","",s)
    return re.sub(r"[^a-z]","",s)
STATES={}   # norm name -> (st, canonical)
DIST={}     # st -> {norm dt name: (dt, name)}
DTINFO={}
for r in json.load(open(B+"geo/mgnrega.json"))["rows"]:
    dt,dn,st,sn=r[0],r[1],r[2],r[3]
    STATES[norm(sn)]=(st,sn.title())
    DIST.setdefault(st,{})[norm(dn)]=(dt,dn)
    DTINFO[dt]=(dn,st)
for k,v in json.load(open(B+"officials/dcs.json")).items():
    st=v["st"]; STATES.setdefault(norm(v["st_name"]),(st,v["st_name"].title()))
    DIST.setdefault(st,{}).setdefault(norm(v["dt_name"]),(int(k),v["dt_name"]))
    DTINFO.setdefault(int(k),(v["dt_name"],st))
# aliases
AL={"nctofdelhi":"delhi","jammuandkashmir":"jammuandkashmir","odisha":"odisha","orissa":"odisha","andamanandnicobarislands":"andamanandnicobar","andamanandnicobar":"andamanandnicobar","dadraandnagarhavelianddamananddiu":"thedadraandnagarhavelianddamananddiu","pondicherry":"puducherry","uttaranchal":"uttarakhand","chattisgarh":"chhattisgarh","telengana":"telangana"}
def state(name):
    n=norm(name); n=AL.get(n,n)
    if n in STATES: return STATES[n]
    for k,v in STATES.items():
        if n and (k.startswith(n) or n.startswith(k) or n in k): return v
    return None
DAL={"bangalore":"bengaluruurban","bengaluru":"bengaluruurban","bangaloreurban":"bengaluruurban","bangalorerural":"bengalururural","mysore":"mysuru","gurgaon":"gurugram","mumbaisuburban":"mumbaisuburban","bombay":"mumbai","calcutta":"kolkata","balasore":"baleshwar","keonjhar":"kendujhar","angul":"anugul","jajpur":"jajapur","boudh":"baudh","sonepur":"subarnapur","deogarh":"debagarh","khurda":"khordha","nabarangpur":"nabarangapur","allahabad":"prayagraj","faizabad":"ayodhya","shimoga":"shivamogga","tumkur":"tumakuru","belgaum":"belagavi","gulbarga":"kalaburagi","bijapur":"vijayapura","bellary":"ballari","chikmagalur":"chikkamagaluru","hassan":"hasan","nilgiris":"thenilgiris","kanyakumari":"kanniyakumari","tuticorin":"thoothukkudi","trichy":"tiruchirappalli","ahmednagar":"ahilyanagar","aurangabad":"chhatrapatisambhajinagar","osmanabad":"dharashiv","gondia":"gondiya","raigad":"raigarh","hoshangabad":"narmadapuram","sri satya sai":"srisathyasai","anantapur":"ananthapuramu","anantapuramu":"ananthapuramu","kutch":"kachchh","panchmahals":"panchmahal","dangs":"dang","kalahandi":"kalahandi","purba medinipur":"purbamedinipur","darjeeling":"darjiling","hooghly":"hugli","howrah":"haora","coochbehar":"koochbehar","leh":"leh","kargil":"kargil","ribhoi":"ribhoi","westkhasihills":"westkhasihills"}
def district(st, name):
    if st is None: return None
    n=norm(name); n=DAL.get(n,n)
    d=DIST.get(st,{})
    if n in d: return d[n]
    if len(n)>=5:
        c=[v for k,v in d.items() if k==n or (k.startswith(n) and len(n)>=6) or (n.startswith(k) and len(k)>=6)]
        if len(c)==1: return c[0]
    return None
DAL.update({"lakhimpurkheri":"kheri","santravidasnagar":"bhadohi","bangloreurban":"bengaluruurban","nellore":"spsrnellore"})
DAL={norm(k):v for k,v in DAL.items()}
