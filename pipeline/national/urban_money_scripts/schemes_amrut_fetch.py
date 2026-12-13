"""AMRUT (1.0 and 2.0) public approved-project pages: state -> city summary -> project list. Resumable."""
import sys, os, re, time
HERE = os.path.dirname(os.path.abspath(__file__)); NAT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(NAT, "money_scripts")); from polite import Client, Blocked
RAW = os.path.join(NAT, "urban_money/raw/schemes/amrut/pages"); os.makedirs(RAW, exist_ok=True)
B = "https://amrut.mohua.gov.in/"
c = Client(retries=2, timeout=60)
def fn(u): return os.path.join(RAW, re.sub(r'[^A-Za-z0-9]+', '_', u[len(B):]) + ".html")
def get(u):
    f = fn(u)
    if os.path.exists(f) and os.path.getsize(f) > 1000: return open(f, errors="ignore").read()
    r = c.get(u)
    if r is None or r.status_code != 200: print("FAIL", u, r and r.status_code, flush=True); return ""
    open(f, "w").write(r.text); return r.text
lists = {"approvedProjects": [], "approvedProjectsAmrut": []}
for prog in lists:
    s = get(B + prog + "/state")
    for u in sorted(set(re.findall(r'href="(' + re.escape(B + prog) + r'/ulb/[^"]+)"', s))):
        t = get(u)
        lists[prog] += sorted(set(re.findall(r'href="(' + re.escape(B + prog) + r'/list/[^"]+)"', t)))
    print(prog, "lists", len(lists[prog]), flush=True)
mode = sys.argv[1] if len(sys.argv) > 1 else "summary"
if mode == "lists":
    order = lists["approvedProjectsAmrut"] + lists["approvedProjects"]
    for i, u in enumerate(order):
        try: get(u)
        except Blocked as e: print("BLOCKED", e, flush=True); break
        if i % 50 == 0: print("list", i, len(order), flush=True)
print("done", flush=True)
