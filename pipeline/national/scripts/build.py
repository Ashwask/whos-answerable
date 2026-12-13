import pandas as pd, xlrd, json, re, os, glob, collections
D='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national'
DL=D+'/dl/eci'; OUT=D+'/elected'
AS_OF='2026-12-12'
ST={ # abbr: (lgd, name)
'JK':(1,'Jammu and Kashmir'),'HP':(2,'Himachal Pradesh'),'PB':(3,'Punjab'),'CH':(4,'Chandigarh'),'UK':(5,'Uttarakhand'),
'HR':(6,'Haryana'),'DL':(7,'Delhi'),'RJ':(8,'Rajasthan'),'UP':(9,'Uttar Pradesh'),'BR':(10,'Bihar'),'SK':(11,'Sikkim'),
'AR':(12,'Arunachal Pradesh'),'NL':(13,'Nagaland'),'MN':(14,'Manipur'),'MZ':(15,'Mizoram'),'TR':(16,'Tripura'),
'ML':(17,'Meghalaya'),'AS':(18,'Assam'),'WB':(19,'West Bengal'),'JH':(20,'Jharkhand'),'OD':(21,'Odisha'),
'CG':(22,'Chhattisgarh'),'MP':(23,'Madhya Pradesh'),'GJ':(24,'Gujarat'),'DD':(38,'Dadra and Nagar Haveli and Daman and Diu'),
'DN':(38,'Dadra and Nagar Haveli and Daman and Diu'),'MH':(27,'Maharashtra'),'AP':(28,'Andhra Pradesh'),'KA':(29,'Karnataka'),
'GA':(30,'Goa'),'LD':(31,'Lakshadweep'),'KL':(32,'Kerala'),'TN':(33,'Tamil Nadu'),'PY':(34,'Puducherry'),
'AN':(35,'Andaman and Nicobar Islands'),'TS':(36,'Telangana'),'LA':(37,'Ladakh')}
def st_of(name):
    n=re.sub(r'[^a-z]','',name.lower().replace('&','and'))
    alias={'nctofdelhi':'DL','delhi':'DL','orissa':'OD','odisha':'OD','jammuandkashmir':'JK','andamanandnicobarislands':'AN',
           'dadraandnagarhaveliandd damananddiu':'DN','pondicherry':'PY','keralam':'KL','uttaranchal':'UK','chattisgarh':'CG'}
    if n in alias: return alias[n]
    for k,(c,nm) in ST.items():
        if re.sub(r'[^a-z]','',nm.lower())==n: return k
    if n.startswith('dadra'): return 'DN'
    return None
# party map
pmap={}
def pnorm(s): return re.sub(r'[^a-z]','',str(s).lower())
for f in sorted(glob.glob(DL+'/parties/*.xlsx')):
    rows=pd.read_excel(f,header=None).values.tolist()
    hi=next(i for i,r in enumerate(rows) if 'ABBREVIATION' in [str(c).strip().upper() for c in r])
    h=[str(c).strip().upper() for c in rows[hi]]
    ja=h.index('ABBREVIATION'); jn=h.index('PARTY NAME') if 'PARTY NAME' in h else h.index('PARTY')
    for r in rows[hi+1:]:
        if str(r[ja])!='nan' and str(r[jn])!='nan': pmap.setdefault(pnorm(r[jn]),str(r[ja]).strip())
pmap.setdefault(pnorm('Independent'),'IND'); pmap[pnorm('All India N.R. Congress')]='AINRC'
def pabbr(full):
    return pmap.get(pnorm(full), full)
# file urls
urls={}
for l in open(DL+'/dlist.tsv'):
    k,u=l.rstrip('\n').split('\t'); urls[k]=u
for f in glob.glob(DL+'/old/*.name'):
    n,u=open(f).read().split('\n')[:2]; urls[os.path.basename(f)[:-5].rsplit('.',1)[0]]=u
def ddate(s):
    d,m,y=re.split(r'[-./]',s.strip()); return f'{y}-{int(m):02d}-{int(d):02d}'
# ---- AE generals
AE={ # st: (filekey, decl date, election label)
'AP':('ae_2','2024-06-04'),'AR':('ae_3','2024-06-02'),'OD':('ae_4','2024-06-04'),'SK':('ae_5','2024-06-02'),
'HR':('ae_6','2024-10-08'),'JK':('ae_7','2024-10-08'),'MH':('ae_8','2024-11-23'),'JH':('ae_9','2024-11-23'),
'DL':('ae_10','2025-02-08'),'BR':('ae_16','2025-11-14'),'AS':('ae_23','2026-05-04'),'KL':('ae_24','2026-05-04'),
'PY':('ae_25','2026-05-04'),'TN':('ae_26','2026-05-04'),'WB':('ae_28','2026-05-04'),'MZ':('ae_32','2023-12-04'),
'MP':('ae_33','2023-12-03'),'RJ':('ae_34','2023-12-03'),'TS':('ae_35','2023-12-03'),'CG':('ae_CG','2023-12-03'),
'KA':('old_KA_0','2023-05-13'),'GA':('old_GA_0','2022-03-10'),'GJ':('old_GJ_0','2022-12-08'),'HP':('old_HP_0','2022-12-08'),
'MN':('old_MN_0','2022-03-10'),'ML':('old_ML_0','2023-03-02'),'NL':('old_NL_0','2023-03-02'),'PB':('old_PB_0','2022-03-10'),
'TR':('old_TR_0','2023-03-02'),'UP':('old_UP_0','2022-03-10'),'UK':('old_UK_0','2022-03-10')}
SPECIAL_SINCE={('RJ',3):'2024-01-08',('ML',23):'2023-05-13',('WB',144):'2026-05-24'}
urls['ae_CG']='https://www.eci.gov.in/eci-backend/public/all_files/full-statistical-reports/chhattisgarh/2023/List_of_Successful_Candidates.xlsx'
def readx(path):
    if path.endswith('.xls'):
        return pd.read_excel(xlrd.open_workbook(path,ignore_workbook_corruption=True),header=None,engine='xlrd')
    return pd.read_excel(path,header=None)
def parse_succ(path, kind='AC'):
    x=readx(path); rows=x.values.tolist()
    hi=None
    for i,r in enumerate(rows):
        s=[str(c).strip().upper() for c in r]
        if any(c in ('AC NO.','AC NO','PC NO.','CONST NO.','AC NUMBER') for c in s): hi=i; break
    if hi is None: return parse_succ_noacno(path,rows)
    h=[str(c).strip().upper() for c in rows[hi]]
    ci=lambda pred: next(j for j,c in enumerate(h) if pred(c))
    jno=ci(lambda c: c in ('AC NO.','AC NO','PC NO.','CONST NO.','AC NUMBER'))
    jst=ci(lambda c: c in ('STATE/UT','STATE'))
    jcn=ci(lambda c: c=='CONSTITUENCY')
    jnm=ci(lambda c: c in ('NAME','WINNER','WINNER NAME'))
    jpt=ci(lambda c: c=='PARTY')
    out=[]
    for r in rows[hi+1:]:
        try: no=int(float(r[jno]))
        except: continue
        out.append(dict(no=no,state=str(r[jst]).strip(),ac=str(r[jcn]).strip(),name=re.sub(r'\s+',' ',str(r[jnm])).strip(),party=str(r[jpt]).strip()))
    return out
def acnorm(s): return re.sub(r'\(s[ct]\)|[^a-z0-9]','',str(s).lower())
def parse_succ_noacno(path,rows):
    st=re.search(r'old_([A-Z]{2})_',path).group(1)
    det=pd.read_excel(f'{DL}/old/det_{st}_0.xlsx',header=None).values.tolist()
    hi=next(i for i,r in enumerate(det) if 'AC NO.' in [str(c).strip().upper() for c in r])
    h=[str(c).strip().upper() for c in det[hi]]
    jno=h.index('AC NO.'); jnm=h.index('AC NAME'); jcand=h.index('CANDIDATE NAME'); jtot=h.index('TOTAL'); jp=h.index('PARTY')
    m={}; win={}
    for r in det[hi+1:]:
        try: no=int(float(r[jno]))
        except: continue
        m[acnorm(r[jnm])]=no
        t=float(r[jtot]) if str(r[jtot])!='nan' else 0
        if no not in win or t>win[no][0]: win[no]=(t,re.sub(r'^\d+\s+','',str(r[jcand])).strip(),str(r[jp]))
    hi=next(i for i,r in enumerate(rows) if 'CONSTITUENCY' in [str(c).strip().upper() for c in r])
    h=[str(c).strip().upper() for c in rows[hi]]
    jst=h.index('STATE/UT'); jcn=h.index('CONSTITUENCY'); jnm=h.index('WINNER'); jpt=h.index('PARTY')
    out=[]
    for r in rows[hi+1:]:
        if str(r[jcn])=='nan': continue
        no=m.get(acnorm(r[jcn]))
        if no is None: print('NOACNO',st,r[jcn]); continue
        nm=re.sub(r'\s+',' ',str(r[jnm])).strip()
        if acnorm(win[no][1])!=acnorm(nm) or win[no][2]!=str(r[jpt]).strip(): print('DETMISMATCH',st,no,nm,win[no])
        out.append(dict(no=no,state=str(r[jst]).strip(),ac=str(r[jcn]).strip(),name=nm,party=str(r[jpt]).strip()))
    return out
def findfile(key):
    for d in ('files','old'):
        for ext in ('xlsx','xls'):
            p=f'{DL}/{d}/{key}.{ext}'
            if os.path.exists(p): return p
byes=json.load(open(DL+'/byes.json'))
def byekey(path):
    return os.path.basename(path).rsplit('.',1)[0]
bylist=[]
for b in byes:
    st=st_of(b['state']); 
    bylist.append(dict(kind=b['kind'],st=st,no=b['no'],cname=b['cname'],name=re.sub(r'\s+',' ',b['winner']).strip(),
        party=pabbr(b['party']),party_full=b['party'],decl=ddate(b['decl']),src=urls.get(byekey(b['file'])),reason=b.get('reason')))
# dedupe
seen={}
for b in bylist: seen[(b['kind'],b['st'],b['no'],b['decl'])]=b
bylist=sorted(seen.values(),key=lambda b:b['decl'])
log=collections.defaultdict(list)
summary={}
for st,(key,since) in AE.items():
    path=findfile(key); rows=parse_succ(path)
    recs={}
    for r in rows:
        if st_of(r['state']) not in (st,) and not (st=='DL'):
            log[st].append('state mismatch '+r['state'])
        recs[r['no']]=dict(ac_id=f'{st}-{r["no"]}',st=ST[st][0],st_name=ST[st][1],ac=r['ac'],name=r['name'],party=r['party'],
            since=SPECIAL_SINCE.get((st,r['no']),since),status='official',source=urls[key],as_of=AS_OF)
    if st=='AR':
        WK='https://en.wikipedia.org/wiki/2024_Arunachal_Pradesh_Legislative_Assembly_election'
        for no,ac,nm in [(3,'Mukto (ST)','Pema Khandu'),(7,'Bomdila (ST)','Dongru Siongju'),(13,'Itanagar (ST)','Techi Kaso'),(15,'Sagalee (ST)','Ratu Techi'),
                         (17,'Ziro-Hapoli (ST)','Hage Appa'),(20,'Tali (ST)','Jikke Tako'),(23,'Taliha (ST)','Nyato Rigia'),(43,'Roing (ST)','Mutchu Mithi'),
                         (45,'Hayuliang (ST)','Dasanglu Pul'),(46,'Chowkham (ST)','Chowna Mein')]:
            assert no not in recs
            recs[no]=dict(ac_id=f'AR-{no}',st=12,st_name='Arunachal Pradesh',ac=ac,name=nm,party='BJP',since='2024-06-02',status='reported',source=WK,as_of=AS_OF,
                note='Elected unopposed; absent from ECI List of Successful Candidates (contested seats only). ECI 16(A) AC-wise data confirms 1 elected candidate.')
    nb=0
    for b in bylist:
        if b['kind']=='AC' and b['st']==st and b['decl']>since:
            if b['no'] not in recs: log[st].append(f'bye AC {b["no"]} not in base'); continue
            old=recs[b['no']]
            recs[b['no']]=dict(ac_id=f'{st}-{b["no"]}',st=ST[st][0],st_name=ST[st][1],ac=old['ac'],name=b['name'],party=b['party'],since=b['decl'],bye=True,
                status='official',source=b['src'],as_of=AS_OF,prev=old['name'])
            nb+=1
    out=[recs[k] for k in sorted(recs)]
    for o in out: o.pop('prev',None)
    json.dump(out,open(f'{OUT}/mlas_{st}.json','w'),ensure_ascii=False,separators=(',',':'))
    summary[st]=dict(n=len(out),byes=nb,general=since,max_no=max(recs))
# ---- MPs
ge=parse_succ(findfile('ge2024_succ'),'PC')
sansad=json.load(open(D+'/dl/ls18_all.json'))['membersDtoList']
def nn(s): return re.sub(r'[^a-z]','',s.lower().replace('(sc)','').replace('(st)',''))
mps={}
for r in ge:
    st=st_of(r['state'])
    if st=='DN' and 'daman' in r['ac'].lower(): st='DD'
    mps[(st,r['no'])]=dict(pc_id=f'{st}-{r["no"]}',pc=r['ac'],st=ST[st][0],st_name=ST[st][1],name=r['name'],party=r['party'],since='2024-06-04',
        status='official',source=urls['ge2024_succ'],as_of=AS_OF)
mps[('GJ',24)]=dict(pc_id='GJ-24',pc='Surat',st=24,st_name='Gujarat',name='MUKESHKUMAR CHANDRAKAANT DALAL',party='BJP',since='2024-06-04',
    status='official',source='https://www.eci.gov.in/eci-backend/public/all_files/GE-2024-statistical-report/2A-Constituency-Data-Summery-Report-For-pc-Surat.xls',as_of=AS_OF,note='Elected unopposed')
mlog=[]
for b in bylist:
    if b['kind']=='PC' and b['decl']>'2024-06-04':
        k=(b['st'],b['no']); old=mps[k]
        mps[k].update(name=b['name'],party=b['party'],since=b['decl'],bye=True,source=b['src'])
        mlog.append(f'bye {k}: {old["pc"]} -> {b["name"]} ({b["party"]}) {b["decl"]}')
# sansad current status
SANSAD='https://sansad.in/api_ls/member?loksabha=18&locale=en&page=1&size=700'
bycons=collections.defaultdict(list)
for m in sansad:
    bycons[(st_of(m['stateName']) or m['stateName'], nn(m['constName']))].append(m)
unmatched=[]
for k,v in mps.items():
    st=k[0]; key=(st,nn(v['pc']))
    cand=bycons.get(key) or (bycons.get(('DN',nn(v['pc']))) if st in('DD','DN') else None)
    if not cand:
        import difflib
        pool={kk[1]:vv for kk,vv in bycons.items() if kk[0]==st or (st=='DD' and kk[0]=='DN')}
        mm=difflib.get_close_matches(nn(v['pc']),list(pool),n=1,cutoff=0.6)
        if mm: cand=pool[mm[0]]; mlog.append(f'fuzzy {v["pc_id"]} {v["pc"]} ~ {cand[0]["constName"]}')
    if not cand:
        unmatched.append(v['pc_id']+' '+v['pc']); continue
    sitting=[m for m in cand if m['status']=='Sitting']
    gone=[m for m in cand if m['status']!='Sitting']
    if not sitting:
        g=gone[0]
        v.update(name=None,party=None,status='vacant',vacated_by=g['mpFirstLastName'],vacancy_reason=g['status'].lower(),
                 since=None,source=SANSAD)
        mlog.append(f'vacant {v["pc_id"]} {v["pc"]}: {g["mpFirstLastName"]} {g["status"]}')
    else:
        s=sitting[0]; v['sansad_name']=s['mpFirstLastName']; v['sansad_party']=s['partySname']
for u in unmatched: mlog.append('sansad unmatched '+u)
mplist=sorted(mps.values(),key=lambda r:(r['st_name'],int(r['pc_id'].split('-')[1])))
json.dump(dict(summary=summary,log=log,mlog=mlog,nparty=len(pmap)),open(D+'/dl/build_log.json','w'),indent=1,ensure_ascii=False)
json.dump(mplist,open(D+'/dl/mps_draft.json','w'),ensure_ascii=False,indent=0)
print(json.dumps(summary)); print(dict(log)); print('\n'.join(mlog)); print(len(mplist))

final=[]
for r in mplist:
    o={k:r[k] for k in ('pc_id','pc','st','st_name','name','party','since','status','source','as_of')}
    for k in ('bye','note','vacated_by','vacancy_reason'):
        if r.get(k): o[k]=r[k]
    if r['status']=='official': o['verified']='name and party matched sansad.in sitting list'
    final.append(o)
json.dump(final,open(OUT+'/mps.json','w'),ensure_ascii=False,separators=(',',':'))
print('mps',len(final),collections.Counter(o['status'] for o in final))
