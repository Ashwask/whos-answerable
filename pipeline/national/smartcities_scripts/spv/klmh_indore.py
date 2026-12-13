import sys, re, html
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
R = BASE + "/raw/spv_indore/"
def tables(f):
    t = open(R + f, errors="ignore").read()
    out = []
    for tb in re.findall(r"<table.*?</table>", t, re.S):
        out.append([[html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c))).strip() for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)] for tr in re.findall(r"<tr.*?</tr>", tb, re.S)])
    return out
def num(x):
    try: return cr(x)
    except: return None
P = []
u1 = "https://www.smartcityindore.org/completed-project/"
for r in tables("completed.html")[0][1:]:
    if len(r) < 9 or not r[0].isdigit(): continue
    P.append(proj(r[1], u1, cost_rs=num(r[3]), status=r[8], contractor=r[2] or None))
u2 = "https://www.smartcityindore.org/proposed-projects-3/"
tb = tables("proposed.html")
for r in tb[0][1:]:
    if len(r) >= 4 and r[0].isdigit(): P.append(proj(r[1], u2, cost_rs=num(r[2]), status=r[3]))
for r in tb[1][1:]:
    if len(r) >= 3 and r[0].isdigit(): P.append(proj(r[1], u2, status=r[2]))
write("Indore", "indore", "MP", "Indore Smart City Development Limited", "https://www.smartcityindore.org", P, [u1, u2],
 "Completed projects table (column 'Implementing Agency' holds the executing firm, stored as contractor; cost is the 'DPR Cost / Estimated Project Cost' column read as INR crore, consistent with the page's total) plus proposed/tendering/DPR projects from smartcityindore.org; no as-of date on pages.")
