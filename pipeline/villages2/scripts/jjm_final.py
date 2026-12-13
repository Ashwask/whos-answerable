import sys, re, json, glob, collections
sys.path.insert(0, sys.argv[1]); dl = sys.argv[2]; gpf = sys.argv[3]; outf = sys.argv[4]
from fetchlib import tables
from matchlib import Matcher
M = Matcher(gpf)
j1 = json.load(open(dl + "/jjm_join.json"))
rows = {k: v for k, v in j1["rows"].items()}
cert = collections.Counter(); cert_unm = collections.Counter(); ncert = 0; lgd_v = {}
for f in sorted(glob.glob(dl + "/j8/ctl*.html")):
    for t in tables(open(f).read()):
        if t and t[0][:8] == ['S.No.', 'State', 'District', 'Block', 'Panchayat', 'Village', 'Village Id', 'LGD Village Code']:
            for r in t[1:]:
                if len(r) != 10 or not r[0].isdigit(): continue
                ncert += 1
                lgd, how = M.match(r[2], r[3], r[4])
                if lgd is None: cert_unm[(r[2], r[3], r[4])] += 1; continue
                cert[str(lgd)] += 1
out = {}
for k, v in rows.items():
    out[k] = [v[0], v[1], cert.get(k, 0), v[3]]
reported100 = {k: v[2] for k, v in rows.items()}
only_cert = [k for k in cert if k not in rows]
st = {"households": sum(v[0] for v in out.values()), "tap": sum(v[1] for v in out.values())}
meta = {
 "source_urls": [
  "https://ejalshakti.gov.in/JJM/JJMReports/Physical/Rpt_JJM_VillageWisePWSReport.aspx (J1: Details of PWS and FHTC coverage, Karnataka, all districts, drill to village list, All Pages)",
  "https://ejalshakti.gov.in/JJM/JJMReports/Physical/JJMRep_HarGharJalVillage.aspx (J8: Details of Har Ghar Jal, as on 11/12/2026, drill to certified village list per district)"],
 "as_of": "JJM IMIS live figures fetched 2026-12-12 (J8 year selector reads 'As on 11/12/2026')",
 "method": "Village rows (26,577 villages, JJM village id, district, block, panchayat name, total households, households with tap connection) from J1, summed per GP. JJM panchayat names joined to LGD GP codes in ka_gp.json by district + block + normalised name, then district, then fuzzy name (ratio >= 0.86 within block, >= 0.92 within district, same first letter). har_ghar_jal_villages = villages in the J8 certified list (gram sabha certified Har Ghar Jal) joined the same way. villages_reported = JJM villages summed into the GP.",
 "fields": ["households", "tap_connections", "har_ghar_jal_villages_certified", "villages_reported"],
 "state_totals_in_source": {"villages": 26577, "households": 10094294, "tap_connections": 9105672, "villages_100pct_fhtc_reported": 18341, "hgj_villages_reported": 14390, "hgj_villages_certified": 12982},
 "coverage": {"gps_total": len(M.gps), "gps_with_jjm_rows": len(out), "villages_joined": sum(v[3] for v in out.values()), "villages_unjoined": sum(x[3] for x in j1["unmatched"]), "jjm_panchayat_names_unjoined": len(j1["unmatched"]), "households_joined": st["households"], "tap_joined": st["tap"], "certified_villages_in_source": ncert, "certified_villages_joined": sum(cert.values()), "certified_gps_without_j1_row": len(only_cert)},
 "reported_100pct_fhtc_villages": reported100,
 "unjoined_jjm_panchayats": j1["unmatched"],
 "caveat": "Households and tap connections are as self-reported by the state on JJM IMIS; 'functional' is not separately verified. JJM village id is not the LGD village code. A few LGD GPs absorb two JJM panchayat spellings."}
json.dump({"meta": meta, "rows": out}, open(outf, "w"), indent=0)
print(meta["coverage"])
