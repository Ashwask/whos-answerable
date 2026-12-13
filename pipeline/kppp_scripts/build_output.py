import json, collections, time
L = json.load(open("../kppp/kppp_listing.json"))
rows = L["rows"]; by_nit = {r["nitId"]: r for r in rows}
queue = json.load(open("../kppp/award_queue.json"))
res = {}
blocks = []
for line in open("../kppp/awards_raw.jsonl"):
    x = json.loads(line)
    if "blocked" in x: blocks.append(x["blocked"]); continue
    res[x["nitId"]] = x
def num(v):
    try: return round(float(str(v).replace(",", "")), 2)
    except Exception: return None
awards, no_sel, http_err, ratio_flag = [], 0, collections.Counter(), 0
status_c = collections.Counter()
for nit in queue:
    x = res.get(nit)
    if not x: continue
    if x.get("http") != 200: http_err[x.get("http")] += 1; continue
    if not x.get("supplierId"): no_sel += 1; continue
    r = by_nit[nit]; status_c[x.get("bidStatus")] += 1
    ecv, bid = num(r["ecv"]), num(x.get("bidValue"))
    if ecv and bid and not (0.2 <= bid / ecv <= 5): ratio_flag += 1
    awards.append([nit, r["tenderNumber"], (r["title"] or "").strip()[:140], r["deptName"], r["locationName"], r["district"],
                   r["publishedDate"], ecv, (x.get("supplierName") or "").strip(), x.get("supplierId"), bid])
# listing summaries
def yr(r): return (r["publishedDate"] or "")[:4]
dept_tot = collections.Counter(r["deptName"] for r in rows)
year_tot = collections.Counter(yr(r) for r in rows)
dept_year = collections.defaultdict(collections.Counter)
for r in rows: dept_year[r["deptName"]][yr(r)] += 1
mapped = sum(1 for r in rows if r["district"])
match_src = collections.Counter((r["district_match"] or "unmapped").split(":")[0] for r in rows)
elig = [r for r in rows if r["publishedDate"] >= "2025-04-01" and not r["bengaluru_city_body"]]
elig_d = collections.Counter(r["district"] or "Unmapped" for r in elig)
aw_d = collections.Counter(a[5] or "Unmapped" for a in awards)
q_d = collections.Counter(by_nit[n]["district"] or "Unmapped" for n in queue)
ecv_d = collections.defaultdict(float)
for a in awards: ecv_d[a[5] or "Unmapped"] += a[7] or 0
elig_ecv = collections.defaultdict(float)
for r in elig: elig_ecv[r["district"] or "Unmapped"] += r["ecv"] or 0
coverage = {d: {"eligible_awarded_tenders": elig_d[d], "queried": q_d[d], "awards_with_winner": aw_d[d],
                "ecv_share_covered": round(ecv_d[d] / elig_ecv[d], 3) if elig_ecv[d] else None} for d in sorted(elig_d)}
top_depts_aw = collections.Counter(a[3] for a in awards).most_common(15)
summary = {
  "source": L["source"], "fetched_at": L["fetched_at"], "search_notes": L["notes"],
  "total_awarded_tenders": len(rows), "by_tenderType": dict(collections.Counter(r["tenderType"] for r in rows)),
  "by_year_published": dict(sorted(year_tot.items())),
  "by_department": [{"deptName": d, "total": n, "by_year": dict(sorted(dept_year[d].items()))} for d, n in dept_tot.most_common()],
  "district_mapping": {"mapped": mapped, "unmapped": len(rows) - mapped, "unmapped_share": round(1 - mapped / len(rows), 4),
                        "by_match_source": dict(match_src)},
  "by_district": dict(collections.Counter(r["district"] or "Unmapped" for r in rows).most_common()),
  "bengaluru_city_body_rows_excluded_from_awards": sum(r["bengaluru_city_body"] for r in rows),
  "total_ecv_rs_as_published": round(sum(r["ecv"] or 0 for r in rows)),
}
json.dump(summary, open("../kppp/kppp_listing_summary.json", "w"), indent=1, ensure_ascii=False)
meta = {
  "source": "Karnataka Public Procurement Portal (kppp.karnataka.gov.in) public JSON service: works/search-eproc-tenders and bids/{nitId}/tender-category/WORKS/get-selected-bid-for-lumpsum",
  "fetched_at": {"listing": L["fetched_at"], "awards_completed": time.strftime("%Y-%m-%dT%H:%M:%S%z")},
  "fields": ["nitId", "tenderNumber", "title", "deptName", "locationName", "district", "published", "ecv_rs", "winner", "supplierId", "bid_rs"],
  "counts": {"awarded_tenders_enumerated": len(rows), "eligible_for_award_fetch": len(elig), "queried": len(queue),
             "responses": len(res), "awards_with_winner": len(awards), "no_selected_bid": no_sel, "http_errors": dict(http_err),
             "bidStatus": dict(status_c), "bid_to_ecv_outside_0.2_to_5": ratio_flag, "blocks": blocks,
             "distinct_suppliers": len({a[9] for a in awards})},
  "coverage_by_district": coverage,
  "top_departments_in_awards": top_depts_aw,
  "notes": [
    "Scope: WORKS tenders with portal status AWARDED (tenderType OPEN and RESERVED), published 2025-04-01 onward, top tenders by ECV per district (up to 120 per district, 150 for unmapped). Not a complete census of awards.",
    "Excluded Bengaluru city bodies: BBMP, GBA, the five Bengaluru city corporations, BSWML, B-SMILE, BWSSB.",
    "Only AWARDED status was queried. 'Evaluation completed' tenders also return a selected bidder on this endpoint but are not awards and are not included.",
    "Values as published: ecv_rs is the search row ECV (tax basis not stated); bid_rs is bidValue (typically tax inclusive). Negotiated values are not used.",
    "winner is supplierName exactly as the portal shows it, often 'PERSON( FIRM )'. supplierId is the KPPP supplier key; no GSTIN, PAN or CIN is exposed.",
    "district is inferred by keyword matching on the office/division name (then the title if needed). State or zonal offices may sit in a different district from the work site.",
  ],
}
json.dump({"meta": meta, "awards": awards}, open("../kppp/kppp_awards.json", "w"), ensure_ascii=False)
print(json.dumps(meta["counts"], indent=1)); print(top_depts_aw[:8])
