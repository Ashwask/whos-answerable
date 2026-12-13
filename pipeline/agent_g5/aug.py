import json,re,subprocess,sys
S='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/agent_g5/'
R='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities/more/raw/'
SN='https://smartnet.niua.org/sites/default/files/resources/'
def ia(ts,name): return f'https://web.archive.org/web/{ts}id_/{SN}{name}', SN+name
def parse(txt):
    return json.loads(subprocess.check_output(['python3','-I',S+'scp.py',txt]))
def row(title,cost_cr,src,orig,asof,extra=''):
    return {"title":title,"sector":None,"cost_rs":int(round(cost_cr*1e7)) if cost_cr is not None else None,"status":"proposed (SCP)","agency":None,"source":src,"source_type":"scp","evidence":"official","as_of":asof,"also_in":[],"note":f"via Internet Archive copy of {orig}. SCP proposal cost, not sanctioned or awarded. {extra}".strip()}
def load(fn): return json.load(open(S+fn))
def save(fn,d): json.dump(d,open(S+fn,'w'),ensure_ascii=False)
SCPNOTE=" SCP rows added from the SmartNet SCP project list via Internet Archive; overlaps with implemented rows are noted, only exact matches merged."
# Kochi
d=load('kochi.json'); src,orig=ia('20220121150725','Kochi_projects.pdf')
for r in parse(R+'kochi/ia_kochi_projects.txt'):
    t=r['title']
    if r['sl']==82: t='24/7 Water Supply Pan-city (Intelligent Water Management Solutions for 24X7 Water Supply)'
    if r['sl']==83: t='Integrated City App (Smart Card Integration and an integrated city app)'
    if r['sl']==6: t+=' (title truncated in source)'
    d['projects'].append(row(f"SCP {r['sl']}: {t}",r['cost_cr'],src,orig,'2016-10-04'))
d['gap_extra']+=SCPNOTE+" Partial overlaps not merged: SCP 69 (Broadway/Ernakulam/Mattancherry markets) vs New Ernakulam Market; SCP 71 (GH super-speciality) vs cancer block; SCP 49 (Nehru Park) vs West Kochi tourist destinations; SCP 22/23 vs Smart Roads."
d['tried']=d['tried'].replace('smartnet.niua.org Kochi_projects.pdf timed out twice (60 s)','smartnet.niua.org Kochi_projects.pdf timed out twice (60 s) but retrieved via Internet Archive (SCP list, used as SCP rows)')
save('kochi.json',d)
# Bhagalpur
d=load('bhagalpur.json'); src,orig=ia('20220625115140','Bhagalpur_projects.pdf')
for r in parse(R+'bhagalpur/ia_bhagalpur_projects.txt'):
    d['projects'].append(row(f"SCP {r['sl']}: {r['title']}",r['cost_cr'],src,orig,'2016-10-05'))
d['gap_extra']+=SCPNOTE+" SCP heads are component-level (e.g. River Front Development Rs 107.50 cr, ITS Command and Control Centre Rs 31.40 cr, ITMS Rs 65.80 cr) and overlap tendered rows (Barari Ghat, ICCC) but do not match one to one, so not merged."
d['tried']+=" SmartNet Bhagalpur_projects.pdf retrieved via Internet Archive."
save('bhagalpur.json',d)
# Port Blair
d=load('pb.json'); src,orig=ia('20240910050413','Port_Blair_projects.pdf')
for r in parse(R+'port-blair/ia_pb_projects.txt'):
    if r['title']=='Green Connect':
        g=[p for p in d['projects'] if p['title'].startswith('Green Connect')][0]
        g.setdefault('also_in',[]).append(src); g['note']+=f" SCP item 3 'Green Connect' proposed at Rs 15.00 cr (via Internet Archive copy of {orig})."
        continue
    d['projects'].append(row(f"SCP {r['sl']}: {r['title']}",r['cost_cr'],src,orig,'2016-10-05'))
d['gap_extra']+=SCPNOTE+" Green Connect merged (news row primary). Marina Road restructuring (Rs 9.97 cr) is part of SCP 6 Marine Esplanade (Rs 150 cr), not merged."
d['tried']=d['tried'].replace('smartnet.niua.org Port_Blair_projects.pdf timed out (60 s)','smartnet.niua.org Port_Blair_projects.pdf timed out (60 s), retrieved via Internet Archive')
save('pb.json',d)
# Kavaratti
d=load('kav.json'); src,orig=ia('20240626111256','kavaratti_scp_0.pdf')
txt=open(R+'kavaratti/ia_kav_scp.txt').read()
i=txt.find('37. ITEMISED COSTS'); j=txt.find('38. RESOURCES PLAN',i)
items=[]
for ln in txt[i:j].split('\n'):
    if re.match(r'\s*\d+\.\s',ln): items.append(ln.strip())
    elif items and ln.strip() and not ln.strip().startswith('Page') and 'MISSION' not in ln: items[-1]+=' '+ln.strip()
for m in [re.match(r'(\d+)\.\s+(.+?)\s*[-–]\s*(?:Rs\.?\s*)?([\d,]+\.\d+)\s*[Ll]a',it) for it in items]:
    if not m: continue
    sl,t,l=m.groups()
    if int(sl)>26: continue
    d['projects'].append(row(f"SCP ABD {sl}: {re.sub(r'\s+',' ',t).strip()}",float(l.replace(',',''))/100,src,orig,None,"Cost given in lakh in Q37 Itemised Costs; SCP document undated."))
d['gap_extra']+=SCPNOTE+" Kavaratti SCP Q37 lists 26 ABD items (pan-city Rs 16.54 cr not itemised there); total outlay Rs 526.61 cr incl. convergence (e.g. NIOT desalination Rs 100 cr, ship). SCP 17 Centralized STP/Septage (Rs 7.25 cr) overlaps the septage plant tender (Rs 37 lakh), not merged."
d['tried']=d['tried'].replace('smartnet.niua.org annexure_kavaratti_0.pdf not retried (timeouts all day)','smartnet SCP kavaratti_scp_0.pdf retrieved via Internet Archive (annexure_kavaratti_0.pdf, 17 MB, not fetched)')
save('kav.json',d)
# Diu
d=load('diu.json'); src,orig=ia('20220119165828','diu_scp_master_fileannexure_11.pdf')
txt=open(R+'diu/ia_diu_annex11.txt').read()
i=txt.rfind('37. ITEMISED COSTS'); j=txt.find('38. RESOURCES PLAN',i); blk=txt[i:j]
blk=blk.replace('management\n','management ')
k=0
blk=re.sub(r'\n\s*(?![→•])',' ',blk)
for m in re.finditer(r'→\s*(.+?)\.{3,}\s*Rs\.?\s*([\d.]+)\s*Crs',blk):
    t=re.sub(r'\s+',' ',m.group(1)).strip(); c=float(m.group(2))
    if t.startswith('Cost escalation'): continue
    k+=1
    if 'coastal promenade' in t:
        p=d['projects'][0]; p.setdefault('also_in',[]).append(src); p['note']+=f" SCP component 'Creation of a continuous coastal promenade' proposed at Rs 72.91 cr (via Internet Archive copy of {orig})."
        continue
    d['projects'].append(row(f"SCP component: {t}",c,src,orig,None,"Block estimate from Q37 Itemised Costs; SCP document undated."))
d['gap_extra']+=SCPNOTE+" Diu SCP Q37 block costs: ABD Rs 1,209.76 cr, pan-city Rs 232.98 cr (cost escalation lines excluded). Coastal promenade merged into the 2025 tender row."
save('diu.json',d)
