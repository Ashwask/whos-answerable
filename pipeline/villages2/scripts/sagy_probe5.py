import sys, re, html as H
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
U = "https://saanjhi.dord.gov.in/GPWiseVDPStatus.aspx"
s, u, h = fetch(U)
f = form_fields(h)
btn = re.search(r'name="([^"]+btnState)" value="Karnataka"', h).group(1); f[btn] = "Karnataka"
s, u2, h2 = fetch(U, f, {"Referer": U})
m = re.search(r'<input type="submit" name="([^"]+)" value="Cholachagud"', h2)
print(m.group(0) if m else None)
i = h2.find('Cholachagud'); print(h2[i-700:i+400])
f = form_fields(h2); f[m.group(1)] = "Cholachagud"
s, u3, h3 = fetch(U, f, {"Referer": U})
open(out + "/vdp_gp.html", "w").write(h3)
print(s, u3, len(h3))
b = h3[h3.find('ContentPlaceHolder1'):]
print(' '.join(H.unescape(re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>', ' ', b, flags=re.S)).split())[:2000])
pc = re.search(r"Report_ST1_RDLC_report\.aspx\?panch_code=(\d+)", h3).group(1)
s, u4, h4 = fetch("https://saanjhi.dord.gov.in/Report_ST1_RDLC_report.aspx?panch_code=" + pc, None, {"Referer": U}, raw=True)
open(out + "/vdp_rep.pdf", "wb").write(h4); sys.exit()
print(s, u4, len(h4))
print(' '.join(H.unescape(re.sub(r'<script.*?</script>|<style.*?</style>|<[^>]+>', ' ', h4, flags=re.S)).split())[:2500])
