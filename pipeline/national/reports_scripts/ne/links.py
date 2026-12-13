import sys, re, urllib.parse
sys.path.insert(0,'/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports_scripts')
import net
pat=re.compile(sys.argv[1],re.I)
for u in sys.argv[2:]:
    try: h=net.get(u)
    except Exception as e: print(u,"ERR",e); continue
    seen=set()
    for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',h,re.S|re.I):
        href=urllib.parse.urljoin(u,m.group(1).strip()); txt=re.sub(r'<[^>]+>|\s+',' ',m.group(2)).strip()
        if (pat.search(href) or pat.search(txt)) and href not in seen:
            seen.add(href); print(u[:40],"|",txt[:90],"|",href)
