import json,sys,time,urllib.request,hashlib,os
cat=json.load(open(sys.argv[1])); out=sys.argv[2]
UA="whos-answerable-civic/0.1 (transparency research)"
want=[l for l in cat['layers'] if l.get('category')=='city-wards' or l['id'] in ('electoral_wards_mumbai_2017','property_tax_chennai_wards')]
man=[]
for l in want:
    if l['id']=='sbm_wards':
        fmt='parquet'
    else:
        fmt='geojson'
    u=(l.get(fmt) or {}).get('url')
    if not u: continue
    fn=f"{l['id']}.{fmt}"; p=os.path.join(out,fn)
    if not os.path.exists(p):
        for a in range(3):
            try:
                r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=300)
                open(p,'wb').write(r.read()); break
            except Exception as e:
                print('retry',fn,e,flush=True); time.sleep(5*(a+1))
        time.sleep(1.1)
    if not os.path.exists(p): continue
    at=l.get('attribution') or {}
    man.append(dict(file=fn,layer_id=l['id'],rows=l.get('rows'),licence=l.get('licence'),
      attribution=(at.get('primary') or {}).get('name'),attribution_url=(at.get('primary') or {}).get('url'),
      publisher=at.get('publisher'),source_check_url=(l.get('source_check') or {}).get('url'),notes=l.get('notes'),
      download_url=u,fetched_by_bharatlas=l.get('fetched_at'),bytes=os.path.getsize(p),
      sha256=hashlib.sha256(open(p,'rb').read()).hexdigest()))
    print('ok',fn,flush=True)
json.dump(dict(org="bharatlas (urbanmorph/geodata)",catalog="https://bharatlas.com/catalog.json",catalog_generated=cat['generated'],
  downloaded="2026-12-12",note="Each file keeps the licence of its upstream publisher, listed per file. bharatlas code is MIT.",
  attribution_text="Ward boundaries via bharatlas (bharatlas.com); original data credited per file: OpenCity / Oorvani Foundation, DataMeet India, Geospatial Delhi Ltd, SBM (Urban) MoHUA, West Bengal AMRUT, OpenStreetMap contributors, datta07/INDIAN-SHAPEFILES.",
  files=man),open(os.path.join(out,'manifest.json'),'w'),indent=1,ensure_ascii=False)
print('done',len(man))
