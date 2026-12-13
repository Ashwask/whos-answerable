import json, re, collections, datetime
import districts as D
raw = json.load(open("../kppp/kppp_listing_raw.json"))
SKIP_DEPTS = {"Bruhat Bengaluru Mahanagara Palike", "Bengaluru Water Supply And Sewerage Board", "Bengaluru West City Corporation",
  "Bengaluru South City Corporation", "Bengaluru Central City Corporation", "Bengaluru East City Corporation", "Bengaluru North City Corporation",
  "Bengaluru Solid Waste Management Limited", "Bengaluru Smart Infrastructure Limited", "Greater Bengaluru Authority"}
SKIP_LOC = re.compile(r"^(BBMP|BWSSB|GBA|BWCC|BECC|BNCC|BSCC|BCCC|BSWML)\b")
out = []
for r in raw["rows"]:
    pd = r["publishedDate"]
    iso = datetime.datetime.strptime(pd[:10], "%d-%m-%Y").date().isoformat() if pd else None
    d, lvl = D.match(r["locationName"]); src = "location"
    if not d:
        d, lvl = D.match(r["title"]); src = "title" if d else None
    skip = r["deptName"] in SKIP_DEPTS or bool(SKIP_LOC.match(r["locationName"] or ""))
    out.append({**{k: r[k] for k in ["id","nitId","tenderNumber","title","ecv","deptId","deptName","locationId","locationName","workCategoryName"]},
        "publishedDate": iso, "tenderType": r["searchTenderType"], "district": d, "district_match": f"{src}:{lvl}" if d else None,
        "bengaluru_city_body": skip})
json.dump({"source": "KPPP works/search-eproc-tenders, status AWARDED, tenderType OPEN and RESERVED, all departments",
           "fetched_at": raw["fetched_at"], "notes": raw["notes"], "rows": out}, open("../kppp/kppp_listing.json", "w"))
print(len(out), sum(o["bengaluru_city_body"] for o in out), "city body rows")
