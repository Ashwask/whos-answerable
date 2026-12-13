import re, html, json, os
BASE='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities'
FETCH='2026-12-13'
def clean(s):
    s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s)
    if re.search('[\u00c2\u00c3\u00e2][\u0080-\u20ff]',s):
        b=bytearray()
        for ch in s:
            try: b+=ch.encode('cp1252')
            except Exception:
                b+=bytes([ord(ch)]) if ord(ch)<256 else ch.encode('utf-8')
        s=b.decode('utf-8',errors='ignore')
    s=s.replace('—',' - ').replace('–',' - ').replace('\xa0',' ').replace('\u201c','"').replace('\u201d','"').replace('\u2019',"'")
    return re.sub(r'\s+',' ',s).strip(' ,')
def rows(t):
    out=[]
    for tr in re.split(r'<tr[\s>]',t,flags=re.I)[1:]:
        cells=[clean(c) for c in re.findall(r'<t[dh][^>]*>(.*?)(?=</t[dh]>|<t[dh][\s>]|</tr>|$)',tr,flags=re.S|re.I)]
        out.append(cells)
    return out
def crore(s):
    if s is None: return None
    m=re.search(r'([\d,]*\.?\d+)',s.replace(',',''))
    if not m: return None
    v=float(m.group(1))
    if re.search(r'lakh|lac',s,re.I): return round(v*1e5)
    return round(v*1e7)
def write(slug,d):
    s=json.dumps(d,ensure_ascii=False,indent=1)
    s=s.replace('—',' - ').replace('–',' - ')
    open(f'{BASE}/spv/{slug}.json','w').write(s)
    print(slug,len(d['projects']))
def proj(title,source,sector=None,cost=None,status=None,agency=None,contractor=None,start=None,completion=None,as_of=FETCH):
    return dict(title=title,sector=sector,cost_rs=cost,status=status,agency=agency,contractor=contractor,start=start,completion=completion,source=source,as_of=as_of)
