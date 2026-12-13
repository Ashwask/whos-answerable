import re, json, os, sys
D = os.path.join(os.path.dirname(__file__), "..", "reports", "_work")
SECT = [
    ("roads", r"\broads?\b|highway|bridge|PMGSY|Pradhan Mantri Gram Sadak|public works|\bPWD\b|R&B|roads and buildings"),
    ("pmgsy", r"PMGSY|Pradhan Mantri Gram Sadak"),
    ("water_supply", r"water supply|drinking water|Jal Jeevan|\bJJM\b|\bPHED\b|public health engineering|rural water|water and sanitation|jal board|NRDWP"),
    ("urban_local_bodies", r"urban local|\bULBs?\b|municipal|municipalit|nagar|corporation[s]? .*urban|urban development|74th Constitutional|urban governance"),
    ("panchayats", r"panchayat|\bPRIs?\b|gram sabha|zilla parishad|73rd Constitutional|rural local bod"),
    ("local_bodies", r"local bod(y|ies)|local self.government|\bLSGI"),
    ("smart_cities", r"smart cit"),
    ("housing", r"housing|\bPMAY|awas|Indira Awaas|slum"),
    ("sanitation", r"sanitation|swachh|sewer|sewerage|solid waste|toilet|faecal|drainage|waste management"),
    ("amrut", r"\bAMRUT\b|Atal Mission"),
    ("rural_development", r"rural development|MGNREGA|MGNREGS|employment guarantee"),
    ("metro", r"\bmetro\b"),
    ("procurement", r"e-?procurement"),
    ("infrastructure_general", r"economic sector|economic and revenue|compliance audit|general and social sector|social and economic sector|general, social and economic|social, economic|social .including local|general, social|economic, general|economic and general|social and general"),
]
EXCL = r"health|irrigation|land records|pension|state finances audit report|state finances audit report|finance accounts|appropriation accounts|revenue sector|state revenues|\bstate finances\b|public sector undertakings|PSUs?\b|state public sector enterprises|goods and services tax|\bGST\b|excise|stamp|mining|forest"

def classify(r):
    if re.search(r"\((Tamil|Hindi|Marathi|Bengali|Odia|Kannada|Malayalam|Telugu|Gujarati|Punjabi|Assamese)\)|\bHindi\b version", r.get("title", ""), re.I):
        return []
    txt = (r.get("title", "") + " " + r.get("summary", ""))
    sec = [k for k, p in SECT if re.search(p, txt, re.I)]
    title = r.get("title", "")
    core = [s for s in sec if s != "infrastructure_general"]
    if not core and "infrastructure_general" not in sec and re.search(EXCL, title, re.I):
        return []
    if not core and "infrastructure_general" not in sec and re.search(EXCL, title, re.I) is None and "Local Bodies" in r.get("sector", ""):
        core = ["local_bodies"]
    return core or (["infrastructure_general"] if "infrastructure_general" in sec else [])

if __name__ == "__main__":
    L = json.load(open(os.path.join(D, "cag_list.json")))
    tot = 0
    for k, rows in L.items():
        for r in rows:
            s = classify(r)
            if s:
                tot += 1
                print(k, s, r["title"][:110])
    print(tot)
