import json, sys, time
from polite import Client, Blocked
OUT = sys.argv[1]
FIELDS = ["id","nitId","tenderNumber","title","ecv","deptId","deptName","locationId","locationName","publishedDate","workCategoryName","tenderType","invitingStrategy","status","itemwise"]
c = Client()
rows, notes = [], []
for tt in ["OPEN", "RESERVED"]:
    page, total = 0, None
    while True:
        try:
            r = c.req("POST", f"works/search-eproc-tenders?page={page}&size=500&order-by-tender-publish=true",
                      json={"category": "WORKS", "status": "AWARDED", "tenderType": tt})
        except Blocked as e:
            notes.append(f"BLOCKED: {e}"); print(e, flush=True); break
        if r is None or r.status_code != 200:
            notes.append(f"{tt} page {page}: HTTP {getattr(r,'status_code',None)}"); print(notes[-1], flush=True); break
        total = int(r.headers.get("x-total-count", 0))
        data = r.json() or []
        for d in data:
            x = {k: d.get(k) for k in FIELDS}; x["searchTenderType"] = tt; rows.append(x)
        print(f"{tt} page {page} got {len(data)} cum {len(rows)} total {total}", flush=True)
        if len(data) < 500: break
        page += 1
    notes.append(f"{tt}: x-total-count {total}")
    if any(n.startswith("BLOCKED") for n in notes): break
json.dump({"fetched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "notes": notes, "rows": rows}, open(OUT, "w"))
print("DONE", len(rows), notes, flush=True)
