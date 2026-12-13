import sys, re, json
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
B = "https://panchatantra.karnataka.gov.in"
s, u, h = fetch(B + "/USER_MODULE/userLogin/loadPanchamitra", {"home_module_id": "3"})
H2 = {"Content-Type": "application/json; charset=utf-8", "X-Requested-With": "XMLHttpRequest", "Authorization": "Bearer null", "Encrypt-id": "null", "Referer": B + "/USER_MODULE/userLogin/loadPanchamitra"}
def op(svc, data):
    s, u, r = fetch(B + "/USER_MODULE/gpDashboard/getOperationWebService?serviceName=%s&serviceType=MASTER" % svc, json.dumps(data), H2)
    return r
for g in sys.argv[3].split(","):
    print(g, op("getGpProfileInformationByGpId", {"gp_id": g})[:700])
