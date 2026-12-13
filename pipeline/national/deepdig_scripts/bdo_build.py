import json, re, collections
from fx import *
from bdo import HON
r=json.load(open(D+'/work_bdo.json')); m=json.load(open(N+'/officials/work/master.json'))
zp_old=json.load(open(N+'/officials/zp.json'))
JUNK=re.compile(r'\b(order|date|page|road|office|block|ward|near|tehsil|nagar|colony|complex|building|vs|information|district|collectorate|campus|sector|floor|bhawan|bhavan|chowk|street|na|nil|vacant|post)\b|^\W|\d',re.I)
def ok_name(n):
  if not n or len(n)<4: return False
  core=HON.sub('',n)
  if JUNK.search(core) and not HON.search(n): return False
  if re.search(r'\b(order date|page|road|office)\b',n,re.I): return False
  return True
def block_of(desig):
  d=re.sub(r'\s+',' ',desig)
  mm=re.search(r'(?:B\.?D\.?O\.?|BDPO|Block Development (?:& Panchayat )?Officer|Janpad Panchayat|Taluka Development Officer|Mandal Parishad Development Officer|MPDO|Group Development Officer|प्रखंड विकास पदाधिकारी|खंड विकास अधिकारी|जनपद पंचायत)\s*[,:\-]?\s*(?:cum [^,]+,\s*)?([A-Zऀ-෿][\wऀ-෿ .\-]{2,40})$',d)
  return mm.group(1).strip(' .,-') if mm else None
def zp_label(desig):
  if re.search(r'chief development officer|मुख्य विकास अधिकारी|\bC\.?D\.?O\b',desig,re.I): return 'Chief Development Officer (heads district development / ZP administration in UP)'
  if re.search(r'deputy development commissioner|उप विकास आयुक्त|\bDDC\b',desig,re.I): return 'Deputy Development Commissioner (CEO, Zila Parishad equivalent)'
  if re.search(r'additional district development commissioner',desig,re.I): return 'Additional District Development Commissioner (CEO, District Development Council)'
  if re.search(r'ADC ?\(D|additional deputy commissioner',desig,re.I): return 'Additional Deputy Commissioner (Development) (CEO, Zila Parishad)'
  if re.search(r'drda',desig,re.I): return 'DRDA head'
  if re.search(r'district development officer',desig,re.I): return 'District Development Officer (CEO, District Panchayat)'
  return 'CEO, Zilla/District Panchayat'
by=collections.defaultdict(dict); stats=collections.Counter()
for k,v in r.items():
  mk=m[k]; st=mk['abbr']
  zps=[];bdos=[];seen=set()
  for x in v['recs']:
    n=x['name']; key=(x['kind'],re.sub(r'\W','',HON.sub('',n)).lower())
    if not ok_name(n) or key in seen: continue
    seen.add(key)
    rec={'name':n,'post':x['designation'],'status':'official','source':x['source'],'as_of':'2026-12-12'}
    if x['kind']=='zp': rec['post_type']=zp_label(x['designation']); zps.append(rec)
    else: rec['block']=block_of(x['designation']); bdos.append(rec)
  if not zps and not bdos: continue
  by[st][k]={'dt':int(k),'dt_name':mk['dt_name'],'st':mk['st'],'st_abbr':st,'zp_ceo':zps,'bdos':bdos,'zp_in_officials_zp_json':k in zp_old}
  stats[(st,'zp')]+=bool(zps); stats[(st,'bdo_dist')]+=bool(bdos); stats[(st,'bdo_n')]+=len(bdos)
for st,d in by.items(): save(f'bdo_zp_{st}.json',d)
tot_zp=sum(1 for st in by for v in by[st].values() if v['zp_ceo']); new_zp=sum(1 for st in by for v in by[st].values() if v['zp_ceo'] and not v['zp_in_officials_zp_json'])
print('districts',sum(len(d) for d in by.values()),'zp',tot_zp,'new zp',new_zp,'bdo districts',sum(1 for st in by for v in by[st].values() if v['bdos']),'bdo records',sum(len(v['bdos']) for st in by for v in by[st].values()))
json.dump({f'{a}|{b}':c for (a,b),c in stats.items()},open(D+'/work_bdo_stats.json','w'))
