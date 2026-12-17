import json, re, os
BASE = "./work/national/smartcities"
FETCH = "2026-12-13"
def clean(s):
    if s is None: return None
    s = re.sub(r"\s*[\u2013\u2014]\s*", ", ", str(s))
    s = re.sub(r"\s+", " ", s).strip()
    return s or None
def cr(x):
    if x in (None, ""): return None
    return round(float(str(x).replace(",", "")) * 1e7)
def lakh(x):
    if x in (None, ""): return None
    return round(float(str(x).replace(",", "")) * 1e5)
def proj(title, source, as_of=FETCH, sector=None, cost_rs=None, status=None, agency=None, contractor=None, start=None, completion=None):
    return {"title": clean(title), "sector": clean(sector), "cost_rs": cost_rs, "status": clean(status),
            "agency": clean(agency), "contractor": clean(contractor), "start": clean(start),
            "completion": clean(completion), "source": source, "as_of": as_of}
def write(city, slug, st, spv, spv_url, projects, source_urls, note):
    d = {"city": city, "slug": slug, "st_abbr": st, "spv": spv, "spv_url": spv_url,
         "projects": projects, "source_urls": source_urls, "note": clean(note)}
    p = os.path.join(BASE, "spv", slug + ".json")
    with open(p, "w") as f: json.dump(d, f, ensure_ascii=False, indent=1)
    print(slug, len(projects))
