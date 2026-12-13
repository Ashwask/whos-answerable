import re, json, time, urllib.request, html, sys
UA="whos-answerable-civic/0.1 (transparency research)"
B="https://panchayat.gov.in/document-category/release-order-of-finance-commission-grants-to-rlbs-issued-by-ministry-of-finance/"
rows=[]
for p in range(1,9):
    u=B if p==1 else B+f"page/{p}"
    t=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":UA}),timeout=60).read().decode('utf8','replace')
    for tr in re.findall(r'<tr[^>]*>(.*?)</tr>',t,re.S):
        title=re.search(r'role="rowheader"[^>]*>(.*?)</td>',tr,re.S)
        if not title: continue
        tds=re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)
        pdf=re.findall(r'href="([^"]+\.pdf)"',tr,re.I)
        rows.append({"title":html.unescape(re.sub('<[^>]+>','',title.group(1))).strip(),"date":re.sub('<[^>]+>','',tds[1]).strip() if len(tds)>1 else None,"pdf":pdf[0] if pdf else None,"list_page":u})
    time.sleep(1.1)
json.dump(rows,open(sys.argv[1],'w'),indent=0)
print(len(rows))
