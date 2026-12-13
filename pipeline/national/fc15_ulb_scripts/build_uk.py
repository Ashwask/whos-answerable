# Uttarakhand: Finance Dept (Vitt Anubhag-4) transfer orders to Director UDD with ULB-wise annexures, posted on udd.uk.gov.in/15-fc/
# Annexures read visually from page images (scans); every group subtotal and grand total checked exactly.
import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build import add,finalize,dump,sha,F
from match import match_all,load
AS_OF='2026-12-13'
T=F+'/raw/uk_tx/'
B='https://cdnbbsr.s3waas.gov.in/s38208974663db80265e9bfe7b222dcb18/uploads/2026/10/'
LIST='https://udd.uk.gov.in/15-fc/'
# file, grant, fy, instalment, order_no, order_date, pages, title, subtotals (Rs thousand)
DOCS=[
 ('t2425_1.txt','03_202610301092706362','tied','2024-25','2024-25 1st instalment (transferred in FY 2025-26)','No. 328996 (E-51940/FCD/IRFC/FFCG/6/2023), Finance Section-4, GoUK','2025-09-09','5-7','15th FC Tied Grant 2024-25 1st instalment transfer to all ULBs (GoI order F-9(3)/FCD/2025-Part(4) dt 02.09.2025)',dict(corp=315510,mun=223289,np=52345,total=591144)),
 ('u2425_1.txt','05_202610301039340247','untied','2024-25','2024-25 1st instalment (transferred in FY 2025-26)','No. 328560 (E-51438/FCD/IRFC/FFCG/5/2023), Finance Section-4, GoUK','2025-09-08','7-9','15th FC Untied Grant 2024-25 1st instalment transfer to all ULBs (GoI order F-9(3)/FCD/2025-Part(4) dt 02.09.2025)',dict(corp=210341,mun=148864,np=34895,total=394100)),
 ('t2425_2.txt','04_2026103072212957','tied','2024-25','2024-25 2nd instalment (transferred in FY 2025-26)','No. 373465 (E-51940/FCD/IRFC/FFCG/6/2023), Finance Section-4, GoUK','2026-02-23','5-7','15th FC Tied Grant 2024-25 2nd instalment transfer to ULBs (76 eligible ULBs)',dict(corp=309149,mun=217581,np=51719,cb=5295,total=583744)),
 ('u2425_2.txt','09_20261030748655333','untied','2024-25','2024-25 2nd instalment (transferred in FY 2025-26)','No. 372377 (E-51438/FCD/IRFC/FFCG/5/2023), Finance Section-4, GoUK','2026-02-18','4-6','15th FC Untied Grant 2024-25 2nd instalment transfer to ULBs (76 of 116 ULBs met entry conditions)',dict(corp=210807,mun=148367,np=35269,cb=3610,total=398053)),
 ('t2526_1.txt','06_202610302085106166','tied','2025-26','2025-26 1st instalment','No. 383752 (E-51940/FCD/IRFC/FFCG/6/2023), Finance Section-4, GoUK','2026-03-29','5-7','15th FC Tied Grant 2025-26 1st instalment transfer to ULBs (72 eligible ULBs)',dict(corp=321415,mun=222988,np=52375,total=596778)),
 ('u2526_1.txt','07_20261030763191774','untied','2025-26','2025-26 1st instalment','No. 383748 (E-51438/FCD/IRFC/FFCG/5/2023), Finance Section-4, GoUK','2026-03-29','5-7','15th FC Untied Grant 2025-26 1st instalment transfer to ULBs (72 of 116 ULBs met entry conditions; GoI order dt 27.03.2026)',dict(corp=214276,mun=148659,np=34918,total=397853)),
]
def rows(fn):
    out=[]
    for l in open(T+fn):
        if l.startswith('#') or not l.strip(): continue
        p=l.rstrip('\n').split('|')
        out.append((p[2],int(p[4]),p[0]) if len(p)>2 else (p[0],int(p[1]),None))
    return out
KIND={}
for l in open(T+'t2425_1.txt'):
    if '|' in l and not l.startswith('#'): p=l.split('|'); KIND[p[2]]=p[0]
EXTRA=dict(Nandanagar='np',Guptkashi='np',Munsyari='np',Joshimath='mun',Pauri='mun',Gadarpur='mun',Nagla='mun',**{'Sultanpur Adampur':'np','Padli Gujjar':'np','Imlikheda':'np','Rampur':'np','Chamiyala':'np','Ghansali':'np','Kaladhungi':'np','Gularbhoj':'np','Agastyamuni':'np','Chakrata CB':'cb','Lansdowne CB':'cb','Nainital CB':'cb','Roorkee CB':'cb'})
def build():
    ulbs={}; sources=[]; checks=[]
    for fn,doc,g,fy,inst,ono,od,pages,title,sub in DOCS:
        p=F+'/docs/UK/'+doc+'.pdf'
        url=B+doc.split('_',1)[1]+'.pdf'
        sources.append(dict(title='Finance Department, Government of Uttarakhand: '+title,url=url,listed_on=LIST,date=od,sha256=sha(p),file='docs/UK/'+doc+'.pdf',annex_pages=pages,stated_subtotals_thousand=sub))
        R=rows(fn); s={}
        cnt={'2024-25_1':(11,32,26,0),'2024-25_2':(11,32,29,4),'2025-26_1':(11,30,31,0)}[fy+'_'+('2' if '2nd' in inst else '1')]
        kinds=['corp']*cnt[0]+['mun']*cnt[1]+['np']*cnt[2]+['cb']*cnt[3]
        assert len(kinds)==len(R),(fn,len(R))
        for (nm,a,_),k in zip(R,kinds): s[k]=s.get(k,0)+a
        s['total']=sum(a for _,a,_ in R)
        ok=all(s.get(k)==v for k,v in sub.items())
        checks.append(dict(doc=doc,grant=g,fy=fy,instalment=inst,n_ulbs=len(R),sums_thousand=s,stated=sub,ok=ok))
        for nm,a,_ in R:
            add(ulbs,nm,fy,dict(grant=g,amount_rs=a*1000,amount_thousand=a,instalment=inst,order_no=ono,order_date=od,source=url,page=pages,read='visual',verified=ok))
    items={n:({'cb'} if n.endswith(' CB') else {'corp','mun','tp'}) for n in ulbs}
    L=load('UK'); byname={u['name']:u['cf_ulb_id'] for u in L}
    ov={'Bhowali':byname['Bhawol Nagar Palika'],'Gauchar':byname['Gochar Municipality'],'Gopeshwar':byname['Chamoli Gopeshwar Municipality'],
        'Chakrata CB':byname['Chakrata Cantt'],'Lansdowne CB':byname['Lansdowne Cantt'],'Nainital CB':byname['Nainital Cantt'],'Roorkee CB':byname['Roorkee Cantt'],
        'Agastyamuni':byname['Augustmuni Nagar Panchayat'],'Muni Ki Reti Dhalwala':byname['Muni Ki Reti Nagar Palika'],'Sultanpur Patti':byname['Sultanpur Town Panchayat'],
        'Dugadda':byname['Dogadda Nagar Palika'],'Kotdwar':byname['Kotdwara Nagar Nigam'],'Devprayag':byname['Devaprayag Nagar Palika']}
    match=match_all('UK',items,ov,cutoff=0.84)
    for n,e in ulbs.items():
        for fy,x in e.items(): x['ocr']=True  # scanned source; read visually from page images
    meta=dict(st=5,st_name='Uttarakhand',status='official',as_of=AS_OF,units='rupees (source annexures in Rs thousand, converted x1000)',
      sources=sources,years=['2024-25','2025-26'],checks=checks,
      ulb_types='kind per source: Nagar Nigam (11), Nagar Palika Parishad, Nagar Panchayat, Cantonment Board; names transliterated from Hindi annexures; source has Hindi names only',
      read_note='Scanned eOffice printouts; tesseract hin+eng OCR was too noisy for the money column, so all annexure rows were read visually from 110 dpi page images; every category subtotal and grand total equals the stated figure exactly; untied/tied ratio per ULB is constant within each pair (0.667 for 2024-25 1st and 2025-26 1st, 0.682 for 2024-25 2nd)',
      not_parsed='Also on the listing: penal interest on delayed 2023-24 2nd instalment tied (436309 thousand incl. cantonments) and untied, transferred 2025 (docs/UK/01_*, 02_*): interest, not grant, not stored; health grants UHWC Rs 81.57 cr and MSSCs Rs 11.40 cr GOs (08_*, 10_*): XV FC health grant, not ULB grant. 2021-22 to 2023-24 regular instalment orders are not on the listing.')
    out=dict(meta=meta,ulbs=finalize(ulbs),match=match)
    dump(out,F+'/UK.json'); return out
if __name__=='__main__':
    o=build(); print('UK',len(o['ulbs']),sum(1 for v in o['match'].values() if v),[c['ok'] for c in o['meta']['checks']])
    for k,v in o['match'].items():
        if not v: print('unmatched',k)
