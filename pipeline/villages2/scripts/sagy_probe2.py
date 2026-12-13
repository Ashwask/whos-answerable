import sys, re
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
U = "https://saanjhi.dord.gov.in/GPWiseVDPStatus.aspx"
s, u, h = fetch(U)
f = form_fields(h)
btn = re.search(r'name="([^"]+btnState)" value="Karnataka"', h).group(1)
f[btn] = "Karnataka"
s, u2, h2 = fetch(U, f, {"Referer": U})
open(out + "/vdp_ka_p1.html", "w").write(h2)
print(s, u2, len(h2))
for t in tables(h2):
    if len(t) > 2:
        for r in t[:6]: print(r)
        print(len(t))
print(re.findall(r'<input[^>]*type="submit"[^>]*value="([^"]*)"', h2)[:20])
