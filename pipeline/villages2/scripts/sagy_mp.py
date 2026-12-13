import sys, re, json, base64, html as H
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
B = "https://saanjhi.dord.gov.in/saanjhimis/reports/Dreports/"
U = B + "SummarReport_chosenGP.aspx"
s, u, h = fetch(U)
for ph in ["2016", "2017", "2018"]:
    if ph != "2016":
        f = form_fields(h); f["ddlphase"] = ph; f["__EVENTTARGET"] = "ddlphase"; f["__EVENTARGUMENT"] = ""
        s, u, h = fetch(U, f, {"Referer": U})
    sel = re.search(r'<select[^>]*name="ddlphase".*?</select>', h, re.S).group(0)
    print("phase", ph, re.findall(r'selected="selected" value="(\d+)"', sel))
    links = sorted(set(H.unescape(x) for x in re.findall(r"href='(rptmpwisedetailedreport\.aspx\?scode=[^']+)'", h)))
    def code(l):
        v = re.search(r"scode=([^&]+)", l).group(1)
        return base64.b64decode(v[12:-12]).decode()
    ka = [l for l in links if code(l) == "29"]
    print(len(links), "ka links", len(ka))
    for l in ka:
        s2, u2, h2 = fetch(B + l, None, {"Referer": U})
        hs = "ls" if "bHM=" in l else "rs"
        open(f"{out}/mp_{ph}_{hs}.html", "w").write(h2)
        ts = [t for t in tables(h2) if len(t) > 2]
        print(ph, hs, [len(t) for t in ts], ts[0][:4] if ts else None)
