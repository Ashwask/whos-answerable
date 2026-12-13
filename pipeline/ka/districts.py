import json,time,urllib.request,urllib.parse
D=["Bagalkote","Ballari","Belagavi","Bengaluru Rural","Bengaluru Urban","Bengaluru South","Bidar","Chamarajanagara","Chikkaballapura","Chikkamagaluru","Chitradurga","Dakshina Kannada","Davanagere","Dharwad","Gadag","Hassan","Haveri","Kalaburagi","Kodagu","Kolar","Koppal","Mandya","Mysuru","Raichur","Shivamogga","Tumakuru","Udupi","Uttara Kannada","Vijayanagara","Vijayapura","Yadgir"]
ALT={"Bengaluru South":["Ramanagara district","Bengaluru South district"],"Kalaburagi":["Kalaburagi district","Gulbarga district"],"Bengaluru Urban":["Bangalore Urban district"],"Bengaluru Rural":["Bangalore Rural district"]}
H={"User-Agent":"civic-accountability-research-prototype/0.1 (ashwin; one-off district outlines)"}
out={}
for d in D:
    for q in ALT.get(d,[])+[f"{d} district"]:
        url="https://nominatim.openstreetmap.org/search?"+urllib.parse.urlencode({"q":q+", Karnataka, India","format":"jsonv2","polygon_geojson":1,"polygon_threshold":0.01,"limit":3})
        with urllib.request.urlopen(urllib.request.Request(url,headers=H),timeout=60) as r: res=json.load(r)
        time.sleep(1.2)
        hit=[x for x in res if x.get("geojson",{}).get("type") in ("Polygon","MultiPolygon") and x.get("addresstype") in ("state_district","district","county")]
        if hit: out[d]={"name":hit[0]["display_name"],"geom":hit[0]["geojson"]}; break
    print(d,"OK" if d in out else "MISSING", out.get(d,{}).get("name","")[:60])
json.dump(out,open("ka_districts.json","w"))
