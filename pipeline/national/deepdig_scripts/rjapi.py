import json, time, sys, os
import requests
UA={'User-Agent':'whos-answerable-civic/0.1 (transparency research)','Content-Type':'application/json','Origin':'https://jaipur.rajasthan.gov.in','Referer':'https://jaipur.rajasthan.gov.in/'}
B='https://districtfrontwebapi.rajasthan.gov.in/'
OUT='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/deepdig/dl/rj'
os.makedirs(OUT,exist_ok=True)
def post(path,body):
  time.sleep(1.1)
  r=requests.post(B+path,data=json.dumps(body),headers=UA,timeout=40)
  return r.status_code,r.text
s,t=post('PublicPortal/JankalyanDepartmentDistrictWebsite/GetDipartmentDistrict',{})
open(OUT+'/districts.json','w').write(t)
print(s,t[:2000])
