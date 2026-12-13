import json,sys,re
B=sys.argv[1]; SC=B+'/smartcities'
P=json.load(open(SC+'/projects.json')); U=json.load(open(SC+'/ulb_match.json'))
rows=[];tl=0;tc=0;nl=0;nt=0;ncost=0;nstat=0;ncon=0;nag=0;ntot=0
for city,d in P.items():
    ps=d['projects']; t=d['totals'] or {}
    nc=sum(1 for p in ps if p.get('cost_rs') is not None); ns=sum(1 for p in ps if p.get('status')); nk=sum(1 for p in ps if p.get('contractor')); na=sum(1 for p in ps if p.get('agency'))
    tl+=len(ps); nl+=1 if ps else 0; ncost+=nc; nstat+=ns; ncon+=nk; nag+=na; ntot+=1 if t else 0
    tp=t.get('projects'); share=('%d%%'%round(100*len(ps)/tp)) if tp and ps else ''
    src=d.get('list_source') or 'none'
    asof=sorted({p.get('as_of') for p in ps if p.get('as_of')})
    rows.append('| %s | %s | %s | %d | %s | %s | %d | %d | %d | %d | %s | %s | %s |'%(city,d['state_abbr'],(d.get('spv') or '').replace('|','/'),len(ps),tp if tp is not None else '',share,nc,ns,na,nk,src,asof[-1] if asof else '',U.get(city,{}).get('ulb_name') or 'no match'))
hdr='| city | ST | SPV | projects listed | official total (1 Mar 2026) | listed/total | with cost | with status | with agency | with contractor | list source | list as_of | CityFinance ULB |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|'
txt=open(SC+'/README_head.md').read().replace('{{TABLE}}',hdr+'\n'+'\n'.join(rows)).replace('{{N_LIST}}',str(nl)).replace('{{N_PROJ}}',str(tl)).replace('{{N_COST}}',str(ncost)).replace('{{N_STAT}}',str(nstat)).replace('{{N_CON}}',str(ncon)).replace('{{N_AG}}',str(nag)).replace('{{N_TOT}}',str(ntot)).replace('{{N_ULB}}',str(sum(1 for v in U.values() if v.get('cf_ulb_id'))))
txt=txt.replace('—',', ').replace('–',' to ')
open(SC+'/README.md','w').write(txt)
print(nl,tl,ncost,nstat,ncon,nag,ntot)
