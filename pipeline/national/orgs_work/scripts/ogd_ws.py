import json, time, urllib.request, urllib.parse
UA="whos-answerable-civic/0.1 (transparency research)"
out={}
off=0
while True:
    url="https://www.data.gov.in/backend/dmspublic/v1/resources?"+urllib.parse.urlencode({"filters[title]":"CSR","format":"json","limit":100,"offset":off})
    d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":UA}),timeout=60))
    rows=d["data"]["rows"]
    for r in rows:
        out[r["uuid"][0] if isinstance(r["uuid"],list) else r["uuid"]]={"title":r["title"][0],"ws":r.get("is_webservice"),"keys":list(r.keys())}
    off+=100; time.sleep(1.1)
    if off>=d["total"] or not rows: break
print(len(out), sum(1 for v in out.values() if v["ws"] in ([1],1)))
print(list(out.values())[0]["keys"])
for u,v in out.items():
    if v["ws"] in ([1],1): print(u,v["title"][:120])
