"""Shared helpers for per-ULB scheme files: state codes, ULB index (CityFinance + ulbfin), name normaliser and matcher."""
import os, re, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); NAT = os.path.dirname(HERE)
OUT = os.path.join(NAT, "urban_money"); RAW = os.path.join(OUT, "raw/schemes")
AS_OF = "2026-12-12"

# ECI code -> (LGD state code, display name, CityFinance code, extra aliases)
STATES = {
 "AN": (35, "Andaman and Nicobar Islands", "AN", ["a&n island", "a&n islands", "andaman & nicobar"]),
 "AP": (28, "Andhra Pradesh", "AP", []), "AR": (12, "Arunachal Pradesh", "AR", []),
 "AS": (18, "Assam", "AS", []), "BR": (10, "Bihar", "BR", []), "CH": (4, "Chandigarh", "CH", []),
 "CG": (22, "Chhattisgarh", "CG", ["chattisgarh"]),
 "DN": (38, "Dadra and Nagar Haveli and Daman and Diu", "DN", ["ut of dnh & dd", "daman diu and dadra nagar haveli", "dadra and nagar haveli and daman & diu", "dnh and dd", "dadra & nagar haveli and daman & diu", "dadra and nagar haveli", "daman and diu"]),
 "DL": (7, "Delhi", "DL", ["nct of delhi", "the government of nct of delhi"]),
 "GA": (30, "Goa", "GA", []), "GJ": (24, "Gujarat", "GJ", []), "HR": (6, "Haryana", "HR", []),
 "HP": (2, "Himachal Pradesh", "HP", []), "JK": (1, "Jammu and Kashmir", "JK", ["jammu & kashmir"]),
 "JH": (20, "Jharkhand", "JH", []), "KA": (29, "Karnataka", "KA", []), "KL": (32, "Kerala", "KL", []),
 "LA": (37, "Ladakh", "LDK", []), "LD": (31, "Lakshadweep", None, []),
 "MP": (23, "Madhya Pradesh", "MP", []), "MH": (27, "Maharashtra", "MH", []), "MN": (14, "Manipur", "MN", []),
 "ML": (17, "Meghalaya", "ML", []), "MZ": (15, "Mizoram", "MZ", []), "NL": (13, "Nagaland", "NL", []),
 "OD": (21, "Odisha", "OD", ["orissa"]), "PY": (34, "Puducherry", "PY", ["pondicherry"]),
 "PB": (3, "Punjab", "PB", []), "RJ": (8, "Rajasthan", "RJ", []), "SK": (11, "Sikkim", "SK", []),
 "TN": (33, "Tamil Nadu", "TN", []), "TS": (36, "Telangana", "TS", []), "TR": (16, "Tripura", "TR", []),
 "UP": (9, "Uttar Pradesh", "UP", []), "UK": (5, "Uttarakhand", "UK", ["uttaranchal"]), "WB": (19, "West Bengal", "WB", []),
}
def _sn(s): return re.sub(r'[^a-z]', '', re.sub(r'\(ut\)', '', s.lower()).replace("&", "and"))
_SMAP = {}
for k, (lgd, nm, cf, al) in STATES.items():
    for a in [nm, k] + al: _SMAP[_sn(a)] = k
_SMAP[_sn("Delhi (UT)")] = "DL"
def st_code(name):
    return _SMAP.get(_sn(name or ""))
SBM_LGD = {35: "AN", 28: "AP", 12: "AR", 18: "AS", 10: "BR", 4: "CH", 22: "CG", 25: "DN", 26: "DN", 38: "LA", 7: "DL", 30: "GA", 24: "GJ", 6: "HR", 2: "HP", 1: "JK", 20: "JH", 29: "KA", 32: "KL", 31: "LD", 23: "MP", 27: "MH", 14: "MN", 17: "ML", 15: "MZ", 13: "NL", 21: "OD", 34: "PY", 3: "PB", 8: "RJ", 11: "SK", 33: "TN", 36: "TS", 16: "TR", 9: "UP", 5: "UK", 19: "WB"}

TYPE_WORDS = [
 "municipal corporation", "muncipal corporation", "municipal corp", "m corp", "mcorp", "nagar nigam", "corporation",
 "city municipal council", "town municipal council", "municipal council", "municipal committee", "nagar palika parishad", "nagar palika",
 "nagar parishad", "nagar panchayat", "town panchayat", "notified area council", "notified area committee", "notified area",
 "municipality", "muncipality", "muncipal council", "cantonment board", "cantt board", "cantonment", "cantt", "town committee", "town area committee",
 "industrial township", "development authority", "urban development authority", "nagar", "council", "board", "committee",
]
TYPE_ABBR = r'\b(m cl|m corp|mcorp|m\.? ?corp\.?|npp|np|nn|tmc|cmc|tp|nac|mc|tc|m|nt|naa|ct|cb|og|ogs|ua|s|v)\b'
def norm(name):
    s = (name or "").lower().replace("&", " and ")
    s = re.sub(r'_[a-z0-9]{1,3}$', '', s)          # SBM disambiguators like DEORI_G
    s = ALIASES.get(re.sub(r'[^a-z]', '', s), s)
    s = re.sub(r'\(.*?\)', ' ', s)           # drop (M CL), (NP) etc.
    s = s.replace(".", " ").replace(",", " ").replace("-", " ").replace("+", " ")
    s = re.sub(r'\s+', ' ', s).strip()
    for w in TYPE_WORDS:
        s = re.sub(r'\b' + w + r'\b', ' ', s)
    s = re.sub(TYPE_ABBR + r'\s*$', ' ', s.strip())
    s = re.sub(r'\bcity\s*$', ' ', s.strip())
    return re.sub(r'[^a-z0-9]', '', s)
ALIASES = {"greatermumbaimunicipalcorporation": "brihanmumbai municipal corporation", "greatermumbai": "brihanmumbai"}
def type_hint(name):
    s = (name or "").lower()
    if re.search(r'corp|nigam|\bm\.? ?corp|\bmc\b|\bnn\b', s): return "Municipal Corporation"
    if re.search(r'cantonment|cantt|\bcb\b', s): return "Cantonment Board"
    if re.search(r'panchayat|\bnp\b|\btp\b|nagar parishad|notified|\bnac\b', s): return "Town Panchayat"
    if re.search(r'municipal|palika|\bm\b|\bm cl\b|\bcmc\b|\btmc\b|council', s): return "Municipality"
    return None

class Index:
    def __init__(self):
        d = json.load(open(os.path.join(OUT, "raw/cf/all_ulbs.json")))["data"]
        self.cf = {}   # ECI -> list of dicts
        self.by_id = {}
        cf2eci = {v[2]: k for k, v in STATES.items() if v[2]}
        for code, v in d.items():
            st = cf2eci.get(code)
            if not st: continue
            for u in v["ulbs"]:
                rec = {"cf_ulb_id": u["_id"], "name": u["name"], "type": u.get("type"), "st": st, "ulb": None, "census": None}
                self.cf.setdefault(st, []).append(rec); self.by_id[u["_id"]] = rec
        self.census = {}
        for f in glob.glob(os.path.join(NAT, "money/ulbfin_*.json")):
            for u in json.load(open(f)).get("ulbs", []):
                r = self.by_id.get(u.get("cf_ulb_id"))
                if r:
                    r["ulb"] = u.get("ulb"); r["census"] = u.get("ulb_census")
                    if u.get("ulb_census"): self.census[str(u["ulb_census"])] = r
        self.nidx = {}
        for st, L in self.cf.items():
            m = {}
            for r in L:
                keys = {norm(r["name"])}
                if " - " in r["name"]: keys.add(norm(r["name"].split(" - ")[0]))
                for k in keys:
                    if k: m.setdefault(k, []).append(r)
            self.nidx[st] = m
    def match(self, st, name, census=None):
        if census is not None and str(census) in self.census:
            r = self.census[str(census)]
            if r["st"] == st: return r, "census_code"
        cands = self.nidx.get(st, {}).get(norm(name), [])
        if len(cands) == 1: return cands[0], "name"
        if len(cands) > 1:
            th = type_hint(name)
            c2 = [c for c in cands if c["type"] == th] if th else []
            if len(c2) == 1: return c2[0], "name+type"
        if cands: return None, "ambiguous"
        q = norm(name)
        if len(q) >= 5:
            import difflib
            keys = [k for k in self.nidx.get(st, {}) if k[:1] == q[:1] and abs(len(k) - len(q)) <= 2]
            sc = sorted(((difflib.SequenceMatcher(None, q, k).ratio(), k) for k in keys), reverse=True)
            if sc and sc[0][0] >= 0.88 and (len(sc) == 1 or sc[1][0] < sc[0][0] - 0.04):
                c = self.nidx[st][sc[0][1]]
                if len(c) == 1: return c[0], "fuzzy_name"
        return None, "none"

def num(s):
    s = (s or "").strip().replace(",", "")
    if s in ("", "-", "NA", "N/A"): return None
    try: return float(s)
    except ValueError: return None
def cr_to_rs(v):
    return None if v is None else int(round(v * 1e7))
