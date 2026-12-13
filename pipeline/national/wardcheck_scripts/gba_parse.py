import re,sys,json
def parse(path):
    lines=open(path,encoding='utf-8',errors='ignore').read().split('\n')
    st=next(i for i,l in enumerate(lines) if 'Annexure II' in l or 'Annexure -2' in l and i>200)
    rows={};cur=None
    rx=re.compile(r'^(\s*)(\d+)\s+(\d+)\s*-\s*(\S.*?)(\s{2,}|$)')
    for l in lines[st:]:
        m=rx.match(l)
        if m and (not cur or int(m.group(3))==cur['no']+1 or int(m.group(3)) not in rows):
            no=int(m.group(3));col=l.index(m.group(4))
            cur={'no':no,'name':m.group(4).strip(),'col':col,'cont':0};rows[no]=cur;continue
        if cur and cur['cont']<2:
            s=l[:cur['col']+3]
            if s.strip()=='' and len(l)>cur['col'] and l[cur['col']:cur['col']+1].strip():
                frag=re.split(r'\s{2,}',l[cur['col']:].strip())[0]
                cur['name']+=' '+frag;cur['cont']+=1
            elif l.strip(): cur['cont']=2  # stop after first non-continuation content line
    return {k:v['name'] for k,v in rows.items()}
if __name__=='__main__':
    print(json.dumps(parse(sys.argv[1]),ensure_ascii=False))
