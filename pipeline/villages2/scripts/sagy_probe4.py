import sys, re, html as H
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
U = "https://saanjhi.dord.gov.in/MAVillageLevel.aspx"
def opts(h, name):
    m = re.search(r'<select[^>]*name="' + re.escape(name) + r'"[^>]*>(.*?)</select>', h, re.S)
    return re.findall(r'<option[^>]*value="([^"]*)"[^>]*>([^<]*)', m.group(1)) if m else []
s, u, h = fetch(U)
P = "ctl00$ContentPlaceHolder1$"
print([o for o in opts(h, P+"ddlState") if 'Karn' in o[1]])
f = form_fields(h); f[P+"ddlState"] = "29"; f["__EVENTTARGET"] = P+"ddlState"; f["__EVENTARGUMENT"]=""
s, u, h = fetch(U, f, {"Referer": U}); d = opts(h, P+"ddlDistrict"); print(d[:5])
f = form_fields(h); f[P+"ddlDistrict"] = d[1][0]; f["__EVENTTARGET"] = P+"ddlDistrict"
s, u, h = fetch(U, f, {"Referer": U}); b = opts(h, P+"ddlBlock"); print(b[:5])
f = form_fields(h); f[P+"ddlBlock"] = b[1][0]; f["__EVENTTARGET"] = P+"ddlBlock"
s, u, h = fetch(U, f, {"Referer": U}); g = opts(h, P+"ddlPanch"); print(g[:5])
f = form_fields(h); f[P+"ddlPanch"] = g[1][0]; f["__EVENTTARGET"] = P+"ddlPanch"
s, u, h = fetch(U, f, {"Referer": U})
open(out + "/mav.html", "w").write(h)
print(re.findall(r'<input[^>]*type="submit"[^>]*>', h))
b = h[h.find('ddlPanch'):]
print(' '.join(H.unescape(re.sub(r'<script.*?</script>|<[^>]+>', ' ', b, flags=re.S)).split())[:1500])
