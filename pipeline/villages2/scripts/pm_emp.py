import sys, re, json
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]; level = sys.argv[3]
from fetchlib import *
B = "https://panchatantra.karnataka.gov.in"
s, u, h = fetch(B + "/USER_MODULE/userLogin/loadContactUs")
H2 = {"Content-Type": "application/json; charset=utf-8", "X-Requested-With": "XMLHttpRequest", "Authorization": "Bearer null", "Encrypt-id": "null", "Referer": B + "/USER_MODULE/userLogin/loadContactUs"}
wd = {"report_level": level, "state_id": "15", "zp_id": "", "tp_id": "", "gp_id": "", "category": "", "designation": ""}
s, u, r = fetch(B + "/USER_MODULE/ajax/getUserManagementWebService?serviceName=getEmpReportData&serviceType=OTHER", json.dumps(wd), H2, timeout=300)
j = json.loads(r)
print({k: v for k, v in j.items() if k != "responseData"})
data = j.get("responseData")
if isinstance(data, str):
    try: data = json.loads(data)
    except Exception: print(data[:300]); data = []
print(type(data), len(data) if data else 0)
KEEP = ["emp_name", "designation", "category", "zilla_panchayat", "taluka_panchayat", "gram_panchayat_name", "gp_id", "tp_id", "zp_id", "village", "ward", "access_level"]
if data:
    print("keys", sorted(data[0].keys()))
    clean = [{k: d.get(k) for k in KEEP if k in d} for d in data]
    json.dump(clean, open(out + "/emp_level%s.json" % level, "w"), ensure_ascii=False)
    from collections import Counter
    print(Counter(c.get("designation") for c in clean).most_common(25))
