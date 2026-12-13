"""Fetch selected/awarded bid per nitId from a queue file. Appends one JSON line per tender
(flushed each time) and writes a checkpoint summary every 100. Resumable."""
import json, os, sys, time
from polite import Client, Blocked
QUEUE, OUT = sys.argv[1], sys.argv[2]
queue = json.load(open(QUEUE))
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        try: done.add(json.loads(line)["nitId"])
        except Exception: pass
todo = [q for q in queue if q not in done]
print(f"queue {len(queue)} done {len(done)} todo {len(todo)}", flush=True)
c = Client()
keep = ["supplierId", "supplierName", "bidValue", "bidStatus", "negotiatedValue", "taxType", "commercialBidType", "ecv"]
consec_err = 0
with open(OUT, "a") as f:
    for i, nit in enumerate(todo, 1):
        try:
            r = c.req("GET", f"bids/{nit}/tender-category/WORKS/get-selected-bid-for-lumpsum")
        except Blocked as e:
            f.write(json.dumps({"nitId": nit, "blocked": str(e)}) + "\n"); f.flush()
            print("BLOCKED", e, flush=True); sys.exit(2)
        rec = {"nitId": nit, "http": r.status_code if r is not None else None, "t": time.strftime("%Y-%m-%dT%H:%M:%S")}
        if r is not None and r.status_code == 200:
            try:
                d = r.json() or {}
                rec.update({k: d.get(k) for k in keep})
                consec_err = 0
            except ValueError:
                rec["err"] = "non-json"; consec_err += 1
        else:
            consec_err += 1
            if r is not None: rec["err"] = r.text[:200]
        f.write(json.dumps(rec) + "\n"); f.flush()
        if consec_err >= 20:
            print("20 consecutive errors, pausing 5 min", flush=True); time.sleep(300); consec_err = 0
        if i % 100 == 0:
            os.fsync(f.fileno())
            json.dump({"checkpoint_at": time.strftime("%Y-%m-%dT%H:%M:%S"), "done_this_run": i, "remaining": len(todo) - i},
                      open(OUT + ".checkpoint.json", "w"))
            print(f"{i}/{len(todo)}", flush=True)
print("DONE", flush=True)
