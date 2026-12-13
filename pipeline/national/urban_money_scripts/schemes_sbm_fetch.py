"""SBM-U public result JSON that sbmurban.org result pages request (same headers the page's jQuery sends: JSON content type, Origin, Referer)."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); NAT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(NAT, "money_scripts")); from polite import Client
RAW = os.path.join(NAT, "urban_money/raw/schemes/sbm/api"); os.makedirs(RAW, exist_ok=True)
A = "https://admin.sbmurban.org/api/v1/websiteapi/websiteapi/"
c = Client(retries=2, timeout=90, headers={"Content-Type": "application/json", "Accept": "application/json, text/javascript, */*; q=0.01", "Origin": "https://sbmurban.org"})
eps = sys.argv[1:] or [("odf_result_2024", "https://sbmurban.org/swachh-certification-2024-25-result"), ("gfc_result_2024", "https://sbmurban.org/gfc-result-2024-25")]
for ep in eps:
    if isinstance(ep, str): ep = (ep, "https://sbmurban.org/")
    r = c.get(A + ep[0], headers={"Referer": ep[1]})
    print(ep[0], r.status_code, len(r.content), r.text[:200].replace("\n", " "), flush=True)
    if r.status_code == 200: open(os.path.join(RAW, ep[0].replace("?", "_").replace("&", "_").replace("=", "-") + ".json"), "wb").write(r.content)
