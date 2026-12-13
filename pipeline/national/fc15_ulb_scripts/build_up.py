# Uttar Pradesh: Directorate of Local Bodies (DLB) release letters with ULB-wise annexures (localbodies.up.nic.in, finance orders list xml/finance.xml)
import json,sys,os,itertools,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build import add,finalize,dump,sha,F
from parse_up import parse
from match_up import match_rows,clean
AS_OF='2026-12-13'
O=F+'/raw/ocr/'
LIST='https://localbodies.up.nic.in/download-pdfs-two.html'
STATED={'corp':1664856071,'mun':4020324033,'np':1866343740,'cb':105261156}
DOCS=[('806_18-11-2025','DLBGO/806 18-11-2025.pdf','2025-26 1st instalment','No. 8/806/320(6)/15va Vi.Aa./2025-26, DLB UP','2025-11-18','15th FC Tied Grant 2025-26 1st instalment, Non-Million Plus Cities: Rs 765.6785 cr to 10 Nagar Nigam, 184 Nagar Palika Parishad, 392 Nagar Panchayat, 12 Cantonment Boards (GoI letter F.15(3)FC-XV/FCD/2020-25 dt 12.11.2025)'),
      ('1057_22-01-2026','DLBGO/1057  22-01-2026.pdf','2025-26 2nd instalment','No. 8/1057/320(6)/15va Vi.Aa./2025-26, DLB UP','2026-01-22','15th FC Tied Grant 2025-26 2nd instalment, Non-Million Plus Cities: Rs 765.6785 cr, same ULB-wise amounts as 1st instalment (GoI letter F.9(8)/FCD/2025-26(Pt.) dt 19.01.2026)')]
def build():
    A,_=parse(open(O+'UP_806_18-11-2025.txt').read()); B,_=parse(open(O+'UP_1057_22-01-2026.txt').read())
    assert [x['sec'] for x in A]==[x['sec'] for x in B]
    # reconcile amounts: rows agreeing in both OCRs are taken; for disagreements pick the combination that makes each section sum equal the stated total
    final=[x['amount'] for x in A]; how=['ocr2agree']*len(A); checks={}
    for sec,tot in STATED.items():
        idx=[i for i,x in enumerate(A) if x['sec']==sec]
        dif=[i for i in idx if A[i]['amount']!=B[i]['amount']]
        base=sum(A[i]['amount'] for i in idx if i not in dif)
        sol=[c for c in itertools.product(*[(A[i]['amount'],B[i]['amount']) for i in dif]) if base+sum(c)==tot]
        if len(sol)==1:
            for i,v in zip(dif,sol[0]): final[i]=v; how[i]='ocr2differ_resolved_by_total'
            ok=True
        else:
            for i in dif: how[i]='ocr2differ_unresolved'
            ok=False
        checks[sec]=dict(n=len(idx),stated_rs=tot,sum_rs=sum(final[i] for i in idx),ok=ok and sum(final[i] for i in idx)==tot,rows_differing_between_ocrs=len(dif))
    mA=match_rows(A); mB=match_rows(B)
    ulbs={}; match={}; sources=[]
    for doc,link,inst,ono,od,title in DOCS:
        sources.append(dict(title='Directorate of Local Bodies, Uttar Pradesh: '+title,url='https://localbodies.up.nic.in/'+link.replace(' ','%20'),listed_on=LIST,date=od,sha256=sha(F+'/docs/UP/'+doc+'.pdf'),file='docs/UP/'+doc+'.pdf',annex_pages='3-13'))
    seen={}
    TYPEN={'corp':'Nagar Nigam','mun':'Nagar Palika Parishad','np':'Nagar Panchayat','cb':'Cantonment Board'}
    for i,(a,b) in enumerate(zip(A,B)):
        m=mA[i] or mB[i]
        nmsrc=clean(a['district']+' '+a['name']) if (mA[i] or not mB[i]) else clean(b['district']+' '+b['name'])
        sl=a['sno'] if re.fullmatch(r'\d+',a['sno'] or '') else (b['sno'] if re.fullmatch(r'\d+',b['sno'] or '') else '?')
        key=f"{nmsrc} [{TYPEN[a['sec']]} sl {sl}]"
        if key in seen: key=f"{nmsrc} [{TYPEN[a['sec']]} row {i+1}]"
        seen[key]=1
        ver=checks[a['sec']]['ok'] and how[i]!='ocr2differ_unresolved'
        for (doc,link,inst,ono,od,title),src in zip(DOCS,sources):
            add(ulbs,key,'2025-26',dict(grant='tied',amount_rs=final[i],instalment=inst,order_no=ono,order_date=od,source=src['url'],page='3-13',read='ocr',ocr_check=how[i],section=TYPEN[a['sec']],verified=ver))
        if m and (m['method']=='contains_othertype' or key.startswith('Ate Porto Amethi')): m=None  # checked by hand: wrong type or ambiguous homonym
        match[key]=m
    meta=dict(st=9,st_name='Uttar Pradesh',status='official',as_of=AS_OF,units='rupees (annexures in rupees)',sources=sources,years=['2025-26'],
      checks=dict(method='Both instalment annexures list the same 598 ULBs with identical amounts; each was OCRed independently (tesseract eng psm4, 300 dpi). Rows where the two OCRs agree are taken; where they differ, the one combination that makes the section sum equal the stated section total is taken.',sections=checks),
      name_note='name_in_source = District + ULB name as OCRed from the English annexure (with type and serial in brackets); where OCR garbled the name, the key keeps the garbled text and match is null',
      not_parsed='Other DLB XV FC letters downloaded to docs/UP/ but not parsed: 2024-25 tied 2nd instalment (5348, Rs 744.87 cr, 575 ULBs; text layer has systematic 1/7 confusion), 2024-25 tied 1st and 2nd balance releases (1403, 1604, 1617), untied 2023-24 to 2025-26 (5205, 5963, 4289, 4291, 1537), Million Plus air quality and water/SWM releases (4773, 5572, 1461, 727, 5488, 5514, 3266), 2022-23 (3209, 2945). Listing subjects are sometimes wrong (806 and 1057 are listed as Untied but the letters are Tied; read the letter).',
      bank_note='Annexures print ULB bank account numbers and IFSC: not stored')
    out=dict(meta=meta,ulbs=finalize(ulbs),match=match)
    dump(out,F+'/UP.json'); return out
if __name__=='__main__':
    o=build(); print('UP',len(o['ulbs']),sum(1 for v in o['match'].values() if v)); print(json.dumps(o['meta']['checks']['sections']))
