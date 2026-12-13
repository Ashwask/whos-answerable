import json,re,sys,os,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from match import match_all
from parse_tn import parse as tnparse
N='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national'
F=N+'/fc15_ulb'; AS_OF='2026-12-12'
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
def dump(o,p):
    t=json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('—','-').replace('–','-'); open(p,'w').write(t)
def add(ulbs,name,fy,part):
    e=ulbs.setdefault(name,{}).setdefault(fy,dict(tied_rs=None,untied_rs=None,mcf_rs=None,total_rs=0,instalment=[],order_no=[],order_date=[],source=[],page=[],ocr=True,verified=True,parts=[]))
    k=part['grant']+'_rs'; e[k]=(e[k] or 0)+part['amount_rs']; e['total_rs']+=part['amount_rs']
    for a,b in (('instalment','instalment'),('order_no','order_no'),('order_date','order_date'),('source','source'),('page','page')):
        if part[b] not in e[a]: e[a].append(part[b])
    e['verified']=e['verified'] and part['verified']; e['parts'].append(part)
def finalize(ulbs):
    for n,fys in ulbs.items():
        for fy,e in fys.items():
            for a in ('instalment','order_no','order_date','source','page'):
                e[a]='; '.join(str(x) for x in e[a])
    return ulbs

# ---------------- CG ----------------
def build_cg():
    rows=json.load(open(F+'/raw/ocr/cg_rows.json'))
    man=json.load(open(F+'/raw/ocr/cg_untied_manual.json'))['man']; man={int(k):v for k,v in man.items()}
    t={int(k):v for k,v in rows['CG_1031_tied_2023-24'].items()}; u={int(k):v for k,v in rows['CG_1029_untied_2023-24'].items()}
    src={'tied':('https://uad.cg.gov.in/Home_Pages/14th_15th_Finance.aspx#1031','1031 (le.anu.), DUAD Chhattisgarh','2026-02-11','docs/CG/CG_1031_tied_2023-24.pdf'),
         'untied':('https://uad.cg.gov.in/Home_Pages/14th_15th_Finance.aspx#1029','1029 (le.anu.), DUAD Chhattisgarh','2026-02-11','docs/CG/CG_1029_untied_2023-24.pdf')}
    ulbs={}; items={}
    for i in range(1,163):
        nm=t[i][0]; ua=man.get(i,u.get(i,[None,None])[1])
        ratio_ok=.655< ua/t[i][1] <.677
        for g,amt_l,pg,how in (('tied',t[i][1],t[i][2],'ocr'),('untied',ua,(u.get(i) or [0,0,None])[2] or (2 if i<=29 else 3 if i<=65 else 4 if i<=101 else 5 if i<=137 else 6),'visual' if i in man else 'ocr')):
            url,ono,od,_=src[g]
            add(ulbs,nm,'2023-24',dict(grant=g,amount_rs=round(amt_l*100000),amount_lakh=amt_l,instalment='full year 2023-24 (released Feb 2026)',order_no=ono,order_date=od,source=url,page=pg,read=how,sl=i,verified=ratio_ok))
        items[nm]={'corp'} if nm.replace(' ','').startswith('NN') else {'mun','tp'}
    ov={'N P Kheragarh':'5dd2472a437ba31f7eb42fac','N P Janjgir':'5dd24729437ba31f7eb42ec8','N P Jashpurnagar':'5dd24729437ba31f7eb42f5a','NP Mandir Hussod':'60a761d345e0b44e1d3bf440','N P Palari':'5dd2472a437ba31f7eb42fe4','N P Bhatgaon(Baloda)':'6012b75ab2fc957f9e1ba9b8','N P Bhatgaon(surajpur)':'5dd24729437ba31f7eb42ef3','N P Nawagarh (Bemetara)':'5dd2472a437ba31f7eb42f8e','N P Nawagarh':'5dd2472a437ba31f7eb42f99','NP Khamhriya':'5dd2472a437ba31f7eb42fb0','N P Berla':'5dd24729437ba31f7eb42ee1','N P Pipniya':'5dd2472a437ba31f7eb42fb4','NP Gourela':'5dd24729437ba31f7eb42ead','N P Jaijaypur':'5dd2472a437ba31f7eb42ff8','N P Rahoud':'5dd2472a437ba31f7eb42ff3','N P Pusour':'5dd2472a437ba31f7eb42f9c','N P Kusmi':'5dd2472a437ba31f7eb42fce','N P Kunra':'5dd2472a437ba31f7eb42fd1'}
    match=match_all('CG',items,ov)
    meta=dict(st=22,st_name='Chhattisgarh',status='official',as_of=AS_OF,units='rupees (source tables in Rs lakh, 2 decimals, converted x100000)',
      sources=[dict(title='DUAD Chhattisgarh 1031 (le.anu.): allotment to ULBs via PFMS of 15th FC tied grant, Non-Million Plus Cities, 2023-24',url='https://uad.cg.gov.in/Home_Pages/14th_15th_Finance.aspx',date='2026-02-11',sha256=sha(F+'/docs/CG/CG_1031_tied_2023-24.pdf'),file='docs/CG/CG_1031_tied_2023-24.pdf',total_lakh=11751.54,how='scanned; OCR tesseract eng psm4; 162 rows; sum equals stated total 11751.54'),
               dict(title='DUAD Chhattisgarh 1029 (le.anu.): allotment to ULBs via PFMS of 15th FC untied grant, Non-Million Plus Cities, 2023-24',url='https://uad.cg.gov.in/Home_Pages/14th_15th_Finance.aspx',date='2026-02-11',sha256=sha(F+'/docs/CG/CG_1029_untied_2023-24.pdf'),file='docs/CG/CG_1029_untied_2023-24.pdf',total_lakh=7834.37,how='scanned; OCR then 33 rows read visually from the page image where OCR failed or misaligned; sum equals stated total 7834.37; every row untied/tied ratio = 0.667')],
      years=['2023-24'],download_note='PDF links on the listing page are ASP.NET postback buttons (the page itself makes the request); bank account numbers in the tables are not stored',
      not_found='Million-Plus (Raipur, Durg-Bhilai UA) air quality / water grants: only work-sanction letters listed, no ULB-wise release table; 2021-22, 2022-23, 2024-25, 2025-26 allotment tables not on the listing (only action-plan letters per ULB)')
    out=dict(meta=meta,ulbs=finalize(ulbs),match=match)
    dump(out,F+'/CG.json'); return out

if __name__=='__main__':
    o=build_cg(); print('CG',len(o['ulbs']),sum(1 for v in o['match'].values() if v))

# ---------------- TN ----------------
TNU='https://www.tnurbantree.tn.gov.in/wp-content/uploads/'
TNDOCS={'15th-CFC-1st-Installment-Tied-and-Untied-Grant-for-ULBs-2025-26':('2025/12/','15th CFC 1st Installment of Tied and Un-Tied Grants for the year 2025-2026 for ULBs','2025-12-01'),
 'CFC-1st-installment-Tied-2024-25':('2025/02/','Grants: 15th CFC 1st Installment of Tied Grant 2024-2025, 16 Municipal Corporations and 120 Municipalities','2025-02-04'),
 'CFC-1st-Installment-Untied2024-25':('2025/02/','Grants: 15th CFC 1st Installment Un-Tied Grant 2024-2025, 16 Municipal Corporations and 120 Municipalities','2025-02-04'),
 'Tied-corporation_Municipalities-2':('2024/04/','Central Grants: 15th CFC recommendation grants, Tied Grant to Non-Million Plus Cities (corporations and municipalities)','2024-04'),
 'Untied-corporation_Municipalities-2':('2024/04/','Central Grants: 15th CFC recommendation grants, Un-Tied Basic Grant to Non-Million Plus Cities (corporations and municipalities)','2024-04'),
 '15th-CFC-Tied-2022-23-2nd-Inst_0001':('2023/08/','15th CFC Tied 2022-23 2nd Installment','2023-08'),
 '15th-CFC-Un-Tied-2022-23-2nd-Inst':('2023/08/','15th CFC Un-Tied 2022-23 2nd Installment','2023-08'),
 '15th-CFC-AAQ-Rs.134.50-Crore-2025-26_0001':('2025/12/','Central Grants: 15th CFC Ambient Air Quality Improvement 2025-26, release of Rs 134.50 crore (Million Plus UAs: Chennai, Madurai, Tiruchirappalli)','2025-12-22')}
SLMAX={'corp':25,'mun':140,'cb':3}
AAQ=[('Chennai Corp','corp',685410710,3),('Tambaram','corp',64973644,3),('Avadi','corp',35125306,3),('Maraimalainagar','mun',15299211,3),('N.Guduvancheri','mun',4657162,3),('Mangadu','mun',4150041,4),('Poonamallee','mun',8023181,4),('Tiruverkadu','mun',9795490,4),('Thirunindravur','mun',4466785,4),('Sholingur','mun',3695377,4),('Thirumazhisai TP','tp',2164227,4),('Naravarikuppam TP','tp',1892070,4),('St.Thomas Mount','cb',4546796,4),
     ('Trichy Corporation','corp',118371752,5),('Thuvakudi','mun',6463385,5),('Koothappar Town Panchayat','tp',2343859,5),('Mannachanallur Town Panchayat','tp',2821003,5),
     ('Madurai Corporation','corp',131922255,6),('Paravai Town Panchayat','tp',3077745,6)]
def build_tn(docs=None):
    ulbs={}; kinds={}; sources=[]; checks=[]
    for doc,(sub,title,date) in TNDOCS.items():
        p=F+'/docs/TN/'+doc+'.pdf'
        sources.append(dict(title='Directorate of Municipal Administration, Tamil Nadu: '+title,url=TNU+sub+doc+'.pdf',date=date,sha256=sha(p),file='docs/TN/'+doc+'.pdf'))
    # MCF air quality 2025-26 (read visually from annexure images; OCR text too noisy for money columns)
    s=sources[-1]
    tot=sum(a for _,_,a,_ in AAQ)
    checks.append(dict(doc='AAQ 2025-26',ulb_sum=tot,cmwssb=235800000,stated_total=1345000000,ok=abs(tot+235800000-1345000000)<=5,note='ULB totals in the annex sum Rs 1 short of the stated Rs 134.50 crore (rounding in source)'))
    for nm,k,a,pg in AAQ:
        add(ulbs,nm,'2025-26',dict(grant='mcf',amount_rs=a,instalment='2025-26 Ambient Air Quality (Million Plus UA)',order_no='Roc.No.36942/2025/L2 (G.O.(D) No.690 MAWS 12.12.2025; MoF Release No.53/2025-26 dt 05.12.2025)',order_date='2025-12-16',source=s['url'],page=pg,read='visual',verified=True))
        kinds[nm]={k}
    # tied/untied
    from collections import defaultdict
    cells=defaultdict(dict)
    for doc in TNDOCS:
        if 'AAQ' in doc or '2024-25' in doc or 'corporation_Municipalities' in doc: continue  # rotated multi-column scans: OCR unreliable, not parsed
        d=F+'/raw/ocr/TN/'+doc
        if not os.path.isdir(d) or not any(f.endswith('.txt') for f in os.listdir(d)): continue
        rows,heads=tnparse(doc)
        url=TNU+TNDOCS[doc][0]+doc+'.pdf'
        for r in rows:
            if r['kind']!='row' or not r['sect'] or not r['grant'] or not r['fy']: continue
            if r['sl']>SLMAX[r['sect']] or not r['amount'] or r['amount']>2_000_000_000: continue
            key=(r['fy'],r['inst'] or '?',r['sect'],r['sl'])
            if r['grant'] in cells[key]: continue
            cells[key][r['grant']]=dict(r,url=url,doc=doc)
    for key,g in cells.items():
        fy,inst,sect,sl=key
        t=g.get('tied'); u=g.get('untied')
        ok = bool(t and u and t['amount'] and u['amount'] and 0.665<=u['amount']/t['amount']<=0.668)
        name=(t or u)['name']
        for gr,r in (('tied',t),('untied',u)):
            if not r: continue
            add(ulbs,name,fy,dict(grant=gr,amount_rs=r['amount'],instalment=f"{inst} instalment {fy}",order_no='Roc.No.'+(r['roc'] or '?'),order_date=r['date'],source=r['url'],page=r['page'],read='ocr',sl=sl,sect=sect,verified=ok))
        kinds.setdefault(name,{sect})
    ov={'Chennai Corp':'5fa24662072dab780a6f156f','N.Guduvancheri':'5eb5845076a3b61f40ba07e3','St.Thomas Mount':'5fcba92f6e7a0139dc6b768e','Trichy Corporation':'5eb5845176a3b61f40ba08de','Ranipettai':'5eb5845076a3b61f40ba0860','Ulunthurpetai':'5eb5845176a3b61f40ba08eb','Namakkal':'5eb5845076a3b61f40ba07e1','Tambaram':'5eb5845076a3b61f40ba089c','Thuvakudi':'5eb5845176a3b61f40ba08db','dappadi':'5eb5845076a3b61f40ba072e','Idappadi':'5eb5845076a3b61f40ba072e','Sholingur':'5eb5845076a3b61f40ba0881','Sholingar':'5eb5845076a3b61f40ba0881','Madurai Corporation':'5eb5845076a3b61f40ba07a8'}
    for n in kinds:
        if n.lower().startswith('gudalur') or n.lower().startswith('kollan'): ov.setdefault(n,None)
    match=match_all('TN',kinds,ov)
    return ulbs,kinds,sources,checks,match

def write_tn():
    ulbs,kinds,sources,checks,match=build_tn()
    # section sums vs stated totals
    from collections import defaultdict
    sums=defaultdict(int); ver=defaultdict(lambda:[0,0])
    for n,f in ulbs.items():
        for fy,e in f.items():
            for pt in e['parts']:
                k=(fy,pt['grant'],pt.get('sect','mcf'),pt['instalment']); sums[k]+=pt['amount_rs']; ver[k][0]+=1; ver[k][1]+=pt['verified']
    for k,v in sorted(sums.items()): checks.append(dict(fy=k[0],grant=k[1],section=k[2],instalment=k[3],rows=ver[k][0],rows_ratio_verified=ver[k][1],sum_rs=v))
    years=sorted({fy for f in ulbs.values() for fy in f})
    meta=dict(st=33,st_name='Tamil Nadu',status='official',as_of=AS_OF,units='rupees',sources=sources,years=years,checks=checks,
      scope='Municipal Corporations, Municipalities and Cantonment Board released by the Directorate of Municipal Administration (tnurbantree.tn.gov.in Fund Release page). Town Panchayats (Directorate of Town Panchayats) are not covered except where they sit in a Million Plus UA annex. Greater Chennai, Coimbatore, Madurai, Tiruchirappalli are Million Plus (no NMPC tied/untied rows).',
      verified_rule='verified=true when OCR tied and untied amounts for the same ULB keep the fixed 60:40 tied:untied ratio (untied/tied between 0.665 and 0.668); false means at least one OCR amount may be misread, check the page',
      how='Scanned proceedings; OCR tesseract eng psm 4 at 300 dpi; MCF air quality annex read visually from page images')
    dump(dict(meta=meta,ulbs=finalize(ulbs),match=match),F+'/TN.json')
    return ulbs,checks,match
if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]=='tn':
    u,c,m=write_tn(); print('TN',len(u),'matched',sum(1 for v in m.values() if v))
    for x in c: print(x)
