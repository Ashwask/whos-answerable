"""Keyword map from KPPP locationName (office/division) to a Karnataka district.
District names and alternate spellings first, then taluk/town names. Word-boundary matching."""
import re

D = {
 "Bagalkote": (["bagalkot", "bagalkote"], ["badami", "bilagi", "hungund", "jamkhandi", "mudhol", "guledgud", "guledagudda", "ilkal", "ilakal", "rabkavi", "banhatti", "terdal", "mahalingpur"]),
 "Ballari": (["ballari", "bellary"], ["siruguppa", "sandur", "kurugodu", "kampli", "toranagallu"]),
 "Vijayanagara": (["vijayanagara", "vijayanagar district"], ["hosapete", "hospet", "hosapet", "hagaribommanahalli", "hadagali", "huvinahadagali", "huvina hadagali", "kudligi", "kotturu", "kottur", "harapanahalli", "hampi"]),
 "Belagavi": (["belagavi", "belgaum", "belgavi"], ["athani", "bailhongal", "chikkodi", "chikodi", "gokak", "hukkeri", "khanapur", "ramdurg", "ramadurga", "raibag", "raybag", "savadatti", "saundatti", "kittur", "nippani", "mudalagi", "mudalgi", "kagwad", "yaragatti", "hirebagewadi"]),
 "Bengaluru Urban": (["bengaluru urban", "bangalore urban"], ["anekal", "yelahanka", "bengaluru", "bangalore", "bengaluru east", "k r puram"]),
 "Bengaluru Rural": (["bengaluru rural", "bangalore rural"], ["devanahalli", "doddaballapur", "doddaballapura", "hoskote", "hosakote", "nelamangala"]),
 "Bidar": (["bidar"], ["aurad", "basavakalyan", "bhalki", "humnabad", "homnabad", "chitguppa", "hulsoor", "kamalnagar"]),
 "Chamarajanagar": (["chamarajanagar", "chamarajanagara"], ["gundlupet", "kollegal", "kollegala", "yelandur", "hanur"]),
 "Chikkaballapur": (["chikkaballapur", "chikkaballapura", "chickballapur", "chikballapur"], ["bagepalli", "chintamani", "gauribidanur", "gowribidanur", "gudibande", "sidlaghatta", "shidlaghatta", "manchenahalli", "cheluru"]),
 "Chikkamagaluru": (["chikkamagaluru", "chikmagalur", "chikkamagalur", "chickmagalur"], ["kadur", "koppa", "mudigere", "narasimharajapura", "n r pura", "sringeri", "shringeri", "tarikere", "ajjampura", "kalasa"]),
 "Chitradurga": (["chitradurga"], ["challakere", "hiriyur", "holalkere", "hosadurga", "molakalmuru", "molkalmur"]),
 "Dakshina Kannada": (["dakshina kannada", "mangaluru", "mangalore"], ["bantwal", "bantwala", "belthangady", "belthangadi", "puttur", "sullia", "moodbidri", "mudbidri", "moodabidri", "kadaba", "ullal", "mulki", "surathkal"]),
 "Davanagere": (["davanagere", "davangere"], ["channagiri", "harihar", "harihara", "honnali", "jagalur", "jagaluru", "nyamathi"]),
 "Dharwad": (["dharwad", "dharwada"], ["hubballi", "hubli", "kalghatgi", "kalaghatagi", "kundgol", "kundagol", "navalgund", "alnavar", "annigeri"]),
 "Gadag": (["gadag"], ["mundargi", "nargund", "naragund", "ron", "shirahatti", "gajendragad", "laxmeshwar", "lakshmeshwar"]),
 "Kalaburagi": (["kalaburagi", "kalaburgi", "gulbarga"], ["afzalpur", "aland", "chincholi", "chittapur", "chitapur", "jevargi", "sedam", "kalagi", "shahabad", "yadrami", "kamalapur kalaburagi"]),
 "Hassan": (["hassan"], ["alur", "arkalgud", "arakalagud", "arsikere", "arasikere", "belur", "channarayapatna", "holenarasipur", "holenarasipura", "sakleshpur", "sakaleshpur", "sakaleshapura"]),
 "Haveri": (["haveri"], ["byadgi", "byadagi", "hanagal", "hangal", "hirekerur", "ranebennur", "ranibennur", "savanur", "shiggaon", "shiggavi", "rattihalli"]),
 "Kodagu": (["kodagu", "coorg", "madikeri"], ["somwarpet", "somavarpet", "virajpet", "virajpete", "kushalnagar", "ponnampet"]),
 "Kolar": (["kolar"], ["bangarapet", "bangarpet", "malur", "mulbagal", "mulabagilu", "srinivaspur", "srinivasapura", "kgf", "robertsonpet"]),
 "Koppal": (["koppal", "koppala"], ["gangavathi", "gangavati", "kushtagi", "yelburga", "yelbarga", "karatagi", "kanakagiri", "kukanoor", "kuknur"]),
 "Mandya": (["mandya"], ["krishnarajpet", "k r pet", "kr pet", "maddur", "malavalli", "nagamangala", "pandavapura", "srirangapatna", "srirangapattana"]),
 "Mysuru": (["mysuru", "mysore"], ["hunsur", "h d kote", "hd kote", "heggadadevankote", "k r nagar", "kr nagar", "krishnarajanagara", "nanjangud", "nanjanagud", "piriyapatna", "periyapatna", "t narasipura", "t narasipur", "saragur", "saligrama"]),
 "Raichur": (["raichur"], ["devadurga", "lingsugur", "lingasugur", "manvi", "sindhanur", "sindhanoor", "maski", "sirwar"]),
 "Ramanagara": (["ramanagara", "ramanagaram", "bengaluru south district"], ["channapatna", "kanakapura", "magadi", "harohalli"]),
 "Shivamogga": (["shivamogga", "shimoga", "shivamoga"], ["bhadravati", "bhadravathi", "hosanagara", "hosanagar", "sagar", "sagara", "shikaripura", "shikaripur", "soraba", "sorab", "thirthahalli", "tirthahalli"]),
 "Tumakuru": (["tumakuru", "tumkur"], ["chikkanayakanahalli", "c n halli", "gubbi", "koratagere", "kunigal", "madhugiri", "pavagada", "sira", "tiptur", "turuvekere"]),
 "Udupi": (["udupi"], ["karkala", "kundapura", "kundapur", "byndoor", "baindur", "brahmavar", "brahmavara", "kapu", "kaup", "hebri"]),
 "Uttara Kannada": (["uttara kannada", "karwar"], ["ankola", "bhatkal", "haliyal", "honnavar", "joida", "kumta", "mundgod", "siddapur", "sirsi", "yellapur", "yellapura", "dandeli"]),
 "Vijayapura": (["vijayapura", "bijapur"], ["basavana bagewadi", "basavanabagewadi", "b bagewadi", "indi", "muddebihal", "sindagi", "sindgi", "talikota", "devara hipparagi", "babaleshwar", "kolhar", "nidagundi", "chadachan", "tikota", "almatti", "alamatti"]),
 "Yadgir": (["yadgir", "yadagiri", "yadgiri"], ["shahapur", "shorapur", "surapura", "surpur", "gurmitkal", "hunsagi", "vadagera"]),
}
EXTRA = {'Bengaluru Urban': ['hebbagodi', 'bommasandra', 'chandapura', 'jigani', 'chikkabanavara', 'doddathoguru', 'attibele'], 'Mysuru': ['hootagalli', 'nanjungud'], 'Vijayapura': ['zalaki', 'almel'], 'Yadgir': ['kembhavi', 'narayanapur', 'hunasagi'], 'Ramanagara': ['bidadi'], 'Kodagu': ['khushalanagar', 'kushalanagara'], 'Uttara Kannada': ['jali', 'honnavara'], 'Raichur': ['rodalabanda', 'turvihal'], 'Bagalkote': ['mahaligpur', 'lokapur', 'hunagund'], 'Kolar': ['vemegal'], 'Shivamogga': ['jog', 'kargal'], 'Dakshina Kannada': ['bajpe', 'kotekar'], 'Belagavi': ['sadalga'], 'Dharwad': ['byahatti']}
EXTRA2 = {'Bagalkote': ['bagalakote', 'guledgudda', 'kerur'], 'Mysuru': ['hunasur'], 'Belagavi': ['mugalkhod', 'harugeri', 'koujalagi', 'hidkal', 'examba'], 'Dakshina Kannada': ['vitla'], 'Shivamogga': ['anavatti'], 'Ballari': ['kudthini', 'tekkalkote']}
for _k, _v in EXTRA2.items():
    EXTRA.setdefault(_k, []).extend(_v)
for _d, _w in EXTRA.items():
    D[_d][1].extend(_w)
DISTRICTS = sorted(D)

def _base(w):
    return w[:-1] if len(w) > 4 and w[-1] in "au" and w[-2] not in "aeiou" else w

def _pat(words):
    alts = sorted({re.escape(_base(w)) for w in words}, key=len, reverse=True)
    return re.compile(r"\b(" + "|".join(alts) + r")[au]?\b")

_DIST = [(d, _pat(v[0])) for d, v in D.items()]
_TALUK = [(d, _pat(v[1])) for d, v in D.items()]

def norm(s):
    s = (s or "").lower()
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def match(text):
    """Return (district, level) or (None, None). Taluk match beats district match
    (offices like 'XYZ Sub Division Mudhol, Bagalkot' are located in the taluk)."""
    t = norm(text)
    if not t:
        return None, None
    tal = {d for d, p in _TALUK if p.search(t)}
    # Bengaluru as a taluk keyword is weak (state HQ offices); only use if nothing else
    strong_tal = tal - {"Bengaluru Urban"} if len(tal) > 1 else tal
    if len(strong_tal) == 1:
        return next(iter(strong_tal)), "taluk"
    dist = {d for d, p in _DIST if p.search(t)}
    if len(dist) == 1:
        return next(iter(dist)), "district"
    if len(strong_tal) > 1 and len(dist) >= 1 and len(strong_tal & dist) == 1:
        return next(iter(strong_tal & dist)), "taluk+district"
    if strong_tal or dist:
        # pick the keyword occurring last in the name (e.g. 'GP Office B.Bagewadi TP Hukkeri')
        best = None
        for d, p in _TALUK + _DIST:
            if d in (strong_tal | dist):
                for m in p.finditer(t):
                    if best is None or m.start() > best[0]:
                        best = (m.start(), d)
        return best[1], "last-match"
    return None, None
