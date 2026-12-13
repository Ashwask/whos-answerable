import csv, json, re, sys, collections, os
SRC, OUT = sys.argv[1], sys.argv[2]
rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
STATE_ABBR = {"Andaman and Nicobar Islands":"AN","Andhra Pradesh":"AP","Arunachal Pradesh":"AR","Assam":"AS","Bihar":"BR","Chandigarh":"CH","Chhattisgarh":"CG","Dadra & Nagar Haveli and Daman & Diu":"DN","Delhi":"DL","Goa":"GA","Gujarat":"GJ","Haryana":"HR","Himachal Pradesh":"HP","Jammu and Kashmir":"JK","Jharkhand":"JH","Karnataka":"KA","Kerala":"KL","Ladakh":"LA","Lakshadweep":"LD","Madhya Pradesh":"MP","Maharashtra":"MH","Manipur":"MN","Meghalaya":"ML","Mizoram":"MZ","Nagaland":"NL","Odisha":"OD","Puducherry":"PY","Punjab":"PB","Rajasthan":"RJ","Sikkim":"SK","Tamil Nadu":"TN","Telangana":"TS","Tripura":"TR","Uttar Pradesh":"UP","Uttarakhand":"UK","West Bengal":"WB"}
INFRA = [
 ("road", r"\b(road|roads|sadak|sarak|highway|bridge|bridges|culvert|pathway|street ?light)\b"),
 ("water", r"\b(drinking water|water supply|jal|jala|pey ?jal|piped water|tap water|water tank|borewell|pond|ponds|sarovar|water tanks|irrigation|canal|check ?dam|watershed|amrit sarovar|water conservation|minor irrigation)\b"),
 ("sanitation", r"\b(sanitation|swachh|swachhata|toilet|toilets|sewer|sewerage|sewage|drainage|drain|solid waste|waste management|faecal|septage|nirmal|odf)\b"),
 ("housing", r"\b(housing|awas|aawas|awaas|house|houses|dwelling|shelter|ashraya|griha nirman|gruha nirmana)\b"),
 ("urban", r"\b(urban|smart city|smart cities|amrut|municipal|municipality|nagar nigam|nagar palika|corporation area|city development|town|towns|ulb|ulbs|slum)\b"),
 ("rural", r"\b(rural development|gram|grama|grameen|gramin|village|villages|panchayat|panchayats|mgnrega|mgnregs|nrega|rurban|pmgsy)\b"),
 ("disaster", r"\b(disaster|flood|floods|cyclone|drought|earthquake|landslide|calamity|calamities|relief fund|sdrf|ndrf|mitigation|cloudburst)\b"),
 ("local_body", r"\b(panchayat|panchayats|panchayati|local bod(y|ies)|municipal|municipality|zilla parishad|zila parishad|gram sabha|municipal wards?|finance commission grants?|ulb|ulbs)\b"),
]
INFRA = [(k, re.compile(p, re.I)) for k,p in INFRA]
SECTOR_INFRA = {"Housing & Shelter":"housing","Utility & Sanitation":"utility","Transport & Infrastructure":"transport"}
INFRA_MIN = re.compile(r"(rural development|urban|housing|panchayati|jal shakti|drinking water|road transport|public works|pwd|municipal|local self|local government|disaster|water resources|irrigation|town planning|swachh)", re.I)
def level(r):
    l = r['level']
    if l.startswith('State'): return 'state'
    if l == 'Central': return 'central'
    st = r['state']
    if st in STATE_ABBR: return 'state'
    if st in ('', 'Nationwide'): return 'central'
    return 'multi-state'
def benef(r):
    b = r['beneficiaries'].strip()
    if b: return b
    return {'person':'Individual','institution':'Institution','mixed':'Mixed'}.get(r['audience'], '')
idx = []
by_state = collections.defaultdict(lambda: {"total":0,"central_or_multi":0,"infra":0,"sectors":collections.Counter(),"infra_tags":collections.Counter()})
flag_counts = collections.Counter()
for r in rows:
    name = re.sub(r'\s+', ' ', r['name'].replace('"', '"')).strip().strip('"').strip()
    name = name.replace('–','-').replace('—','-')
    lv = level(r)
    st = r['state'].strip()
    sector = r['sector'].strip()
    ministry = re.sub(r'\s+', ' ', r['ministry_or_department']).strip().replace('–','-').replace('—','-')
    text = ' '.join([name, ministry])
    tags = []
    for k, rx in INFRA:
        if rx.search(name): tags.append(k)
    if not tags and sector in SECTOR_INFRA: tags.append(SECTOR_INFRA[sector])
    if not tags and INFRA_MIN.search(ministry) and sector in ('', 'Agriculture, Rural & Environment', 'Housing & Shelter', 'Utility & Sanitation', 'Transport & Infrastructure', 'Public Safety, Law & Justice'):
        m = INFRA_MIN.search(ministry).group(1).lower()
        tags.append('urban' if 'urban' in m or 'municipal' in m or 'town' in m else 'rural' if 'rural' in m or 'panchayat' in m or 'local' in m else 'water' if 'water' in m or 'jal' in m or 'irrigation' in m else 'housing' if 'housing' in m else 'road' if 'road' in m or 'public works' in m or 'pwd' in m else 'disaster' if 'disaster' in m else 'sanitation')
    for t in tags: flag_counts[t] += 1
    slug = r['slug']
    url = f"https://www.myscheme.gov.in/schemes/{slug}" if r['on_myscheme'] == 'yes' else r['url']
    abbr = STATE_ABBR.get(st, '' if st in ('', 'Nationwide') else 'MULTI')
    budget = r['budget_2026_27_cr']
    try: budget = round(float(budget), 2) if budget else None
    except ValueError: budget = None
    idx.append([slug, name, ministry, lv, abbr if abbr != 'MULTI' else st, sector, benef(r), url, tags, budget, 1 if r['on_myscheme']=='yes' else 0])
    keys = [abbr] if abbr and abbr != 'MULTI' else ([STATE_ABBR[s.strip()] for s in st.split(',') if s.strip() in STATE_ABBR] if abbr == 'MULTI' else ['_CENTRAL'])
    for k in keys:
        d = by_state[k]; d["total"] += 1; d["sectors"][sector or "unclassified"] += 1
        if tags: d["infra"] += 1
        for t in tags: d["infra_tags"][t] += 1
meta = {"source":"The Schemes Register (github.com/urbanmorph/schemes), https://india-schemes.pages.dev/schemes.csv",
        "release":"schemes-register-2026.12","snapshot":"2026-12-04","licence":"Derived data CC BY 4.0 (code MIT); each underlying government source keeps its own terms. Attribution: The Schemes Register (github.com/urbanmorph/schemes)",
        "fields":["id","name","ministry_or_dept","level","state","sector","beneficiary","official_url","infra_tags","budget_2026_27_cr","on_myscheme"],
        "notes":"level: central/state/multi-state. state: ECI two-letter code, empty for central, or the source's list text for multi-state. official_url: myScheme page when myScheme lists it, else the register's scheme page (which links the source document). infra_tags: keyword flags (road, water, sanitation, housing, urban, rural, disaster, local_body) from the scheme name; when the name gives none, the sector (housing, utility, transport) or the ministry name; heuristic, not an official classification. Rows sourced only from a state budget book are heads that budget names; the register makes no claim they are all schemes.",
        "fetched":"2026-12-12","count":len(idx),"infra_flag_counts":dict(flag_counts)}
json.dump({"meta":meta,"rows":idx}, open(os.path.join(OUT,'schemes_index.json'),'w'), ensure_ascii=False, separators=(',',':'))
bs = {k:{"total":v["total"],"infra":v["infra"],"sectors":dict(v["sectors"].most_common()),"infra_tags":dict(v["infra_tags"])} for k,v in sorted(by_state.items())}
json.dump({"meta":{"source":meta["source"],"release":meta["release"],"licence":meta["licence"],"notes":"Keys are ECI state codes; _CENTRAL = central and nationwide schemes. Multi-state schemes count once in each named state. Counts are not comparable across states: they reflect how much each state's own sources publish (see the register's caveats)."},"states":bs}, open(os.path.join(OUT,'schemes_by_state.json'),'w'), ensure_ascii=False, separators=(',',':'))
print(len(idx), flag_counts, sum(1 for x in idx if x[8]))
