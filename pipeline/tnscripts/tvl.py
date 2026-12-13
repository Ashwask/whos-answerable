import re,json,sys
L=open(sys.argv[1]).read().split('\n')[:932]
blocks=[];cur=None;key=None
for l in L:
    m=re.match(r'^\s*(Name of the Work|AS Date|Estimate Amount|Date of Tender|Date of Work Order|Present Stage of work|Expenditure So far)\s*:\s*(.*)$',l)
    if m:
        key=m.group(1)
        if key=='Name of the Work': cur={}; blocks.append(cur)
        cur[key]=m.group(2).strip()
    elif l.strip() and cur is not None and key=='Name of the Work':
        cur[key]+=' '+l.strip()
    elif l.strip() and cur is not None and key and re.match(r'^\s{20,}\S',l):
        cur[key]+=' '+l.strip()
json.dump(blocks,sys.stdout,indent=0)
