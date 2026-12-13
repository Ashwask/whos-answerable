import sys, re, json, glob, collections
sys.path.insert(0, sys.argv[1]); dl = sys.argv[2]; gpf = sys.argv[3]; outf = sys.argv[4]
from fetchlib import tables
from matchlib import Matcher, norm
M = Matcher(gpf)
PH = {"2016": "Phase I", "2017": "Phase II", "2018": "Phase III", "2019": "Phase IV", "2020": "Phase V", "2021": "Phase VI", "2022": "Phase VII", "2023": "Phase VIII"}
SRC_MP = "https://saanjhi.dord.gov.in/saanjhimis/reports/Dreports/rptmpwisedetailedreport.aspx (linked from SummarReport_chosenGP.aspx, MoRD SAGY portal)"
SRC_VDP = "https://saanjhi.dord.gov.in/GPWiseVDPStatus.aspx (Panchayat wise VDP Report, MoRD SAGY portal)"
out = {}; stats = collections.Counter()
def key(d, b, g):
    lgd, how = M.match(d, b, g)
    stats["match_" + str(how)] += 1
    return (str(lgd) if lgd else f"{d}|{b}|{g}"), how
mp_rows = []
for f in sorted(glob.glob(dl + "/mp_*.html")):
    ph, hs = re.search(r"mp_(\d+)_(ls|rs)", f).groups()
    for t in tables(open(f).read()):
        for r in t:
            if len(r) == 8 and r[0].isdigit():
                mp_rows.append((ph, hs, r))
for ph, hs, r in mp_rows:
    _, st, const, mp, d, b, g, up = r
    k, how = key(d, b, g)
    mp = re.sub(r'^(Shri|Sh\.|Smt\.|Km\.|Dr\.|Prof\.)\s*', '', mp.strip()).strip()
    out[k] = {"mp": mp, "house": "Lok Sabha" if hs == "ls" else "Rajya Sabha", "constituency": const or None, "phase": PH[ph], "vdp_uploaded_on": up, "source": SRC_MP, "gp_name_in_source": g, "district_in_source": d, "block_in_source": b, "match": how}
vdp = json.load(open(dl + "/vdp_phases.json"))
for ph, rows in vdp.items():
    for d, b, g in rows:
        k, how = key(d, b, g)
        if k in out:
            if out[k]["phase"] != PH[ph]: out[k]["phase_in_vdp_report"] = PH[ph]
            continue
        out[k] = {"mp": None, "house": None, "phase": PH[ph], "source": SRC_VDP, "gp_name_in_source": g, "district_in_source": d, "block_in_source": b, "match": how, "note": "MP name not published on public SAGY pages for this phase"}
json.dump(out, open(outf, "w"), ensure_ascii=False, indent=1)
print(len(mp_rows), "mp rows;", len(out), "gps;", sum(1 for v in out.values() if v["mp"]), "with MP;", sum(1 for k in out if k.isdigit()), "lgd-keyed", dict(stats))
