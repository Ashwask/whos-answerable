"""Build national/urban_money/schemes_ulb_<ST>.json from downloaded official scheme data (AMRUT 1.0/2.0, SBM-U, PMAY-U, optional XV FC)."""
import os, re, json, glob, html, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from schemes_common import *

recs = defaultdict(list)   # st -> [(name, census, scheme, payload)]
SOURCES = []
unmapped_states = defaultdict(int)

# ---------- PMAY-U city-wise PDF ----------
PMAY_URL = "https://pmay-urban.gov.in/uploads/progress-pdfs/City_wise_Progress_PMAY-U_090925.pdf"
PMAY_ASOF = "2025-09-09"
def parse_pmay():
    p = os.path.join(RAW, "pmay/citywise.txt")
    if not os.path.exists(p): return
    L = open(p, errors="ignore").read().splitlines()
    numre = r'(-?[\d,]+(?:\.\d+)?)'
    rowre = re.compile(r'^\s*(\d+)\s+(.*?)\s+' + r'\s+'.join([numre] * 6) + r'\s*$')
    st = None; buf = []; rows = []; prev = None; prev_expects = False
    skip = re.compile(r'City / Urban Area wise|Financial Progress|^Sr\.|State / City|^No\.|Sanctioned|Investment Assistance|^\s*Central')
    for l in L:
        s = l.strip()
        if not s or skip.search(s): continue
        m = rowre.match(l)
        if m:
            name = m.group(2).strip()
            if prev is not None and buf:
                if prev_expects or name:
                    give = buf if name else buf[:1]
                    prev["name"] += " " + " ".join(give); buf = buf[len(give):]
            if not name:
                name = " ".join(buf); prev_expects = True
            else:
                prev_expects = False
            buf = []
            v = [num(x) for x in m.groups()[2:]]
            prev = {"st": st, "name": name, "inv": v[0], "ca_s": v[1], "ca_r": v[2], "san": v[3], "gro": v[4], "com": v[5]}
            rows.append(prev); continue
        sc = st_code(s)
        if sc and not re.search(r'\d', s):
            if prev is not None and buf and prev_expects: prev["name"] += " " + " ".join(buf)
            st = sc; buf = []; prev = None; prev_expects = False; continue
        if re.match(r'^\s*\d+\s*$', s): continue
        buf.append(s)
    for r in rows:
        if not r["st"]: continue
        recs[r["st"]].append((r["name"], None, "pmay_u", {
            "sanctioned": None if r["san"] is None else int(r["san"]), "grounded": None if r["gro"] is None else int(r["gro"]),
            "completed": None if r["com"] is None else int(r["com"]),
            "investment_rs": cr_to_rs(r["inv"]), "central_assistance_sanctioned_rs": cr_to_rs(r["ca_s"]),
            "central_assistance_released_rs": cr_to_rs(r["ca_r"]), "unit": "houses (Nos); money in rupees converted from Rs crore",
            "scheme_phase": "PMAY-U (2015 to 2024)", "status": "official", "source": PMAY_URL, "as_of": PMAY_ASOF, "source_name": r["name"]}))
    SOURCES.append({"name": "PMAY-U City / Urban Area wise progress (MoHUA)", "url": PMAY_URL, "licence": "Government of India public document (GODL-India terms for reuse)", "as_of": PMAY_ASOF, "rows": len(rows)})

# ---------- SBM-U ----------
SBM_ODF = "https://admin.sbmurban.org/api/v1/websiteapi/websiteapi/odf_result_2024"
SBM_GFC = "https://admin.sbmurban.org/api/v1/websiteapi/websiteapi/gfc_result_2024"
def parse_sbm():
    f = os.path.join(RAW, "sbm/api/odf_result_2024.json")
    if os.path.exists(f):
        rows = json.load(open(f))["data"]["odfResult_2023"]
        for x in rows:
            st = SBM_LGD.get(x.get("state_code")) or st_code(x.get("State"))
            if not st: unmapped_states["sbm:" + str(x.get("State"))] += 1; continue
            recs[st].append((x["ULB"], x.get("ulbId"), "sbm_odf", {
                "odf_status": x.get("certificate"), "final_status": x.get("finalStatus"), "result": x.get("resultStatus"),
                "assessment": x.get("typeOfAssessment"), "certified_on": (x.get("certificationDate") or "")[:10] or None,
                "valid_till": (x.get("expiryDate") or "")[:10] or None, "validity": x.get("expiryStatus"),
                "census_town_code": x.get("ulbId"), "district": x.get("District"), "cycle": "Swachh Certification 2024-25",
                "status": "official", "source": "https://sbmurban.org/swachh-certification-2024-25-result", "data_url": SBM_ODF, "as_of": AS_OF, "source_name": x["ULB"]}))
        SOURCES.append({"name": "SBM-U Swachh Certification (ODF / ODF+ / ODF++ / Water+) results 2024-25", "url": "https://sbmurban.org/swachh-certification-2024-25-result", "data_url": SBM_ODF, "licence": "Government of India public website (GODL-India terms for reuse)", "as_of": AS_OF, "rows": len(rows)})
    f = os.path.join(RAW, "sbm/api/gfc_result_2024.json")
    if os.path.exists(f):
        rows = json.load(open(f))["data"]["gfcResult"]
        for x in rows:
            st = SBM_LGD.get(x.get("stateId")) or st_code(x.get("State"))
            if not st: unmapped_states["sbm:" + str(x.get("State"))] += 1; continue
            recs[st].append((x["ULBName"], x.get("ulbId"), "sbm_gfc", {"garbage_free_star": x.get("GFCRating"), "label": x.get("GFCStar"),
                "cycle": "Garbage Free City star rating 2024-25", "status": "official", "source": "https://sbmurban.org/gfc-result-2024-25", "data_url": SBM_GFC, "as_of": AS_OF}))
        SOURCES.append({"name": "SBM-U Garbage Free City star rating results 2024-25", "url": "https://sbmurban.org/gfc-result-2024-25", "data_url": SBM_GFC, "licence": "Government of India public website (GODL-India terms for reuse)", "as_of": AS_OF, "rows": len(rows)})

# ---------- AMRUT 1.0 and 2.0 ----------
AB = "https://amrut.mohua.gov.in/"
def cells(tr):
    return [html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', c))).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
def page(fn):
    s = open(fn, errors="ignore").read()
    return re.sub(r'<!--.*?-->', '', s, flags=re.S)
def pfile(u): return os.path.join(RAW, "amrut/pages", re.sub(r'[^A-Za-z0-9]+', '_', u[len(AB):]) + ".html")
def parse_amrut():
    for prog, key, sectors, label in [("approvedProjects", "amrut2", ["water_supply", "sewerage_septage", "water_body_rejuvenation", "parks_green_space"], "AMRUT 2.0"),
                                      ("approvedProjectsAmrut", "amrut1", ["water_supply", "sewerage_septage", "drainage", "urban_transport", "parks"], "AMRUT (1.0)")]:
        sf = pfile(AB + prog + "/state")
        if not os.path.exists(sf): continue
        s = page(sf); ncity = 0; nlist = 0; nproj = 0
        for tr in re.findall(r'<tr>(.*?)</tr>', s, re.S):
            m = re.search(r'href="(' + re.escape(AB + prog) + r'/ulb/[^"]+)"', tr)
            if not m: continue
            st = st_code(cells(tr)[1])
            if not st: unmapped_states[key + ":" + cells(tr)[1]] += 1; continue
            uf = pfile(m.group(1))
            if not os.path.exists(uf): continue
            for tr2 in re.findall(r'<tr>(.*?)</tr>', page(uf), re.S):
                m2 = re.search(r'href="(' + re.escape(AB + prog) + r'/list/[^"]+)"', tr2)
                c = cells(tr2)
                if not m2 or len(c) < 4: continue
                city = c[1] or "(city name blank on source page)"; vals = [num(x) for x in c[2:]]
                tot = {"projects": None if vals[0] is None else int(vals[0]), "cost_rs": cr_to_rs(vals[1]), "by_sector": {}}
                for i, sec in enumerate(sectors):
                    if 2 + 2 * i + 1 < len(vals):
                        tot["by_sector"][sec] = {"projects": None if vals[2 + 2 * i] is None else int(vals[2 + 2 * i]), "cost_rs": cr_to_rs(vals[3 + 2 * i])}
                payload = {"programme": label, "totals": tot, "source": m.group(1).replace("/list/", "/ulb/").rsplit("/", 1)[0] if False else m.group(1).rsplit("/", 1)[0].replace("/list/", "/ulb/"),
                           "status": "official", "as_of": AS_OF, "projects": None, "source_name": city}
                lf = pfile(m2.group(1))
                if os.path.exists(lf):
                    projs = []
                    for tr3 in re.findall(r'<tr>(.*?)</tr>', page(lf), re.S):
                        c3 = cells(tr3)
                        if len(c3) >= 5 and c3[0].isdigit():
                            projs.append({"title": c3[1], "sector": c3[2], "cost_rs": cr_to_rs(num(c3[3])), "status_text": c3[4] or None,
                                          "agency": None, "status": "official", "source": m2.group(1), "as_of": AS_OF})
                    seen = set(); ded = []
                    for q in projs:
                        k = (q["title"], q["sector"], q["cost_rs"], q["status_text"])
                        if k not in seen: seen.add(k); ded.append(q)
                    if len(ded) < 0.5 * len(projs):
                        payload["source_rows"] = len(projs)
                        payload["note"] = "Source page repeats identical project rows (%d rows, %d distinct); duplicates removed, city totals as published." % (len(projs), len(ded))
                        projs = ded
                    payload["projects"] = projs; payload["projects_source"] = m2.group(1); nlist += 1; nproj += len(projs)
                recs[st].append((city, None, key, payload)); ncity += 1
        SOURCES.append({"name": label + " approved projects (state, city and project lists, amrut.mohua.gov.in)", "url": AB + prog + "/state", "licence": "Government of India public website (GODL-India terms for reuse)", "as_of": AS_OF, "rows": ncity, "cities_with_project_lists": nlist, "projects": nproj})

# ---------- XV FC (optional, written by schemes_fc15_fetch.py) ----------
def parse_fc15():
    f = os.path.join(RAW, "fc15/fc15_rows.json")
    if not os.path.exists(f): return
    d = json.load(open(f))
    for r in d["rows"]:
        recs[r["st"]].append((r["name"], None, "fc15", r["payload"]))
    SOURCES.extend(d.get("sources", []))

parse_pmay(); parse_sbm(); parse_amrut(); parse_fc15()

idx = Index()
summary = {}
for st in sorted(set(list(recs) + list(idx.cf))):
    lgd, stname, cfc, _ = STATES[st]
    ulbs = {}; unmatched = []; cnt = defaultdict(int)
    def slot(r, name):
        if r:
            k = r["cf_ulb_id"]
            if k not in ulbs: ulbs[k] = {"name": r["name"], "ulb": r["ulb"], "cf_ulb_id": r["cf_ulb_id"], "census_town_code": r["census"]}
            return ulbs[k]
        return None
    for name, census, scheme, p in recs.get(st, []):
        r, how = idx.match(st, name, census)
        if not r:
            unmatched.append({"scheme": scheme, "source_name": name, "census_town_code": census, "reason": how, "data": p}); cnt["unmatched_" + scheme] += 1; continue
        u = slot(r, name); cnt[scheme] += 1
        if scheme == "pmay_u":
            if "pmay_u" in u:   # two rows matched the same ULB: keep both
                u.setdefault("pmay_u_extra", []).append(p)
            else: u["pmay_u"] = p
        elif scheme in ("sbm_odf", "sbm_gfc"):
            sb = u.setdefault("sbm_u", {"status": "official", "as_of": AS_OF})
            if scheme == "sbm_odf":
                sb.update({k: p[k] for k in ("odf_status", "final_status", "result", "assessment", "certified_on", "valid_till", "validity", "cycle")})
                sb["source"] = p["source"]; sb["data_url"] = p["data_url"]
            else:
                sb["garbage_free_star"] = p["garbage_free_star"]; sb["gfc_cycle"] = p["cycle"]; sb["gfc_source"] = p["source"]
        elif scheme in ("amrut1", "amrut2"):
            am = u.setdefault("amrut", {})
            am["amrut_2_0" if scheme == "amrut2" else "amrut_1_0"] = {k: v for k, v in p.items() if k != "source_name"}
        elif scheme == "fc15":
            u["fc15"] = p
        u.setdefault("_match", {})[scheme] = {"how": how, "source_name": name}
    for u in ulbs.values():
        if "sbm_u" in u and "odf_status" not in u["sbm_u"]: u["sbm_u"]["source"] = u["sbm_u"].get("gfc_source")
    out = {"meta": {"st": st, "st_lgd": lgd, "st_name": stname, "as_of": AS_OF,
                    "sources": [s for s in SOURCES],
                    "notes": "Keys are CityFinance ULB _id. Matching: SBM rows by census town code via national/money/ulbfin where available, else by normalised name within state (type words like Municipal Corporation, Nagar Palika Parishad, (M CL) stripped). Ambiguous or unmatched rows are kept under 'unmatched'. Money in rupees (sources publish Rs crore, multiplied by 1e7). AMRUT project lists carry no agency field on the public pages (agency null). PMAY-U figures are the cumulative PMAY-U (2015 to 2024) city-wise table dated 09-09-2025. Smart Cities Mission: smartcities.gov.in did not respond (connect timeout) on 2026-12-12, so smart_city is absent.",
                    "counts": dict(cnt)},
           "ulbs": ulbs, "unmatched": unmatched}
    if not ulbs and not unmatched: continue
    txt = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    txt = txt.replace("\u2013", "-").replace("\u2014", "-").replace("\u2012", "-").replace("\u2015", "-")
    open(os.path.join(OUT, f"schemes_ulb_{st}.json"), "w").write(txt)
    summary[st] = dict(cnt, ulbs=len(ulbs))
json.dump({"summary": summary, "unmapped_states": unmapped_states, "sources": SOURCES}, open(os.path.join(RAW, "build_summary.json"), "w"), indent=1)
for st, c in sorted(summary.items()): print(st, c)
print("unmapped states", dict(unmapped_states))
