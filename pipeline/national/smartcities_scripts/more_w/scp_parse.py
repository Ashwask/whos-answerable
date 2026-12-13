"""scp_parse.py TXT -> prints JSON list of {sl,title,sector,cost_cr} from NIUA 'List of Projects as per SCP' text."""
import sys, re, json
lines = open(sys.argv[1], encoding='utf-8', errors='ignore').read().splitlines()
rows = []; sector = None; pending = []
num = re.compile(r'^\s*(\d{1,3})?\s{2,}(.*?)\s{2,}([\d,]+\.?\d*)\s*$')
for ln in lines:
    if not ln.strip() or 'Projects in SCP' in ln or ln.strip().startswith('Note') or 'List of Projects' in ln:
        continue
    m = re.match(r'^\s*(\d{1,3})\s+(.*?)\s{2,}([\d,]+\.?\d*)\s*$', ln) or re.match(r'^\s{2,}(\d{1,3})\s*$', ln) and None
    m2 = re.match(r'^\s*(\d{1,3})?\s*(.*?)\s{3,}([\d,]+\.?\d*)\s*$', ln)
    if m2 and m2.group(3):
        sl, t, c = m2.group(1), m2.group(2).strip(), m2.group(3)
        t = ' '.join(pending + ([t] if t else [])).strip(); pending = []
        rows.append({'sl': sl, 'title': t.strip('" '), 'sector': sector, 'cost_cr': float(c.replace(',', ''))})
    else:
        s = ln.strip()
        if re.match(r'^\d{1,3}\s', s) or (rows and False):
            pending.append(re.sub(r'^\d{1,3}\s+', '', s))
        elif s.isupper() or (len(s) < 80 and not pending and not s.endswith(',')):
            if pending: pending.append(s)
            else: sector = s
        else:
            pending.append(s)
print(json.dumps(rows, ensure_ascii=False, indent=0))
