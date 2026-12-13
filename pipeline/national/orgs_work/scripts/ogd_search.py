import json, time, urllib.request, urllib.parse, sys
UA="whos-answerable-civic/0.1 (transparency research)"
out={}
for q in ["CSR","Corporate Social Responsibility"]:
    off=0
    while True:
        url="https://www.data.gov.in/backend/dmspublic/v1/resources?"+urllib.parse.urlencode({"filters[title]":q,"format":"json","limit":100,"offset":off})
        req=urllib.request.Request(url,headers={"User-Agent":UA})
        d=json.load(urllib.request.urlopen(req,timeout=60))
        rows=d["data"]["rows"]
        for r in rows:
            u=r["uuid"][0] if isinstance(r.get("uuid"),list) else r.get("uuid")
            out[u]={"title":r["title"][0],"datafile":(r.get("datafile") or [None])[0],"catalog":(r.get("catalog_title") or [None])[0],"published":(r.get("published_date") or [None])[0],"alias":(r.get("node_alias") or [None])[0]}
        off+=100; time.sleep(1.1)
        if off>=d["total"] or not rows: break
json.dump(out,open("dl/ogd/csr_resources.json","w"),indent=0)
print(len(out))
