import sys, re, json
sys.path.insert(0, sys.argv[1]); out = sys.argv[2]
from fetchlib import *
B = "https://panchatantra.karnataka.gov.in"
s, u, h = fetch(B + "/USER_MODULE/userLogin/loadContactUs")
H2 = {"Content-Type": "application/json; charset=utf-8", "X-Requested-With": "XMLHttpRequest", "Authorization": "Bearer null", "Encrypt-id": "null", "Referer": B + "/USER_MODULE/userLogin/loadContactUs"}
s, u, r = fetch(B + "/USER_MODULE/ajax/getPanchatantraMasterWebServices?service_name=getDistrictMasterDataByStateId", json.dumps({"STATE_CODE": "15", "order_by": "DISTRICT_NAME_ENG"}), H2)
print(r[:500])
s, u, r = fetch(B + "/USER_MODULE/ajax/getUserManagementWebService?serviceName=getContactUsDetails&serviceType=MASTER", json.dumps({"lang": "en"}), H2)
print(r[:300])
