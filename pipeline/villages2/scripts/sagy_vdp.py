import sys, re, json
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
U = "https://saanjhi.dord.gov.in/GPWiseVDPStatus.aspx"
res = {}
for ph in ["2016","2017","2018","2019","2020","2021","2022","2023"]:
    s, u, h = fetch(U)
    f = form_fields(h); f["ctl00$ContentPlaceHolder1$ddl_phase"] = ph; f["__EVENTTARGET"] = "ctl00$ContentPlaceHolder1$ddl_phase"; f["__EVENTARGUMENT"] = ""
    s, u, h = fetch(U, f, {"Referer": U})
    m = re.search(r'name="([^"]+btnState)" value="Karnataka"', h)
    if not m: print(ph, "no karnataka"); continue
    f = form_fields(h); f[m.group(1)] = "Karnataka"
    s, u, h2 = fetch(U, f, {"Referer": U})
    rows = []
    for mm in re.finditer(r'lbldistrict_name_\d+">([^<]*)</span>.*?lblGPs_\d+">([^<]*)</span>.*?btnpanchayat_name" value="([^"]*)"', h2, re.S):
        rows.append([x.strip() for x in mm.groups()])
    res[ph] = rows
    print(ph, len(rows), rows[:2])
json.dump(res, open(out + "/vdp_phases.json", "w"), indent=0)
