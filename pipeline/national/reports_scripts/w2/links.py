import sys,re,urllib.parse
sys.path.insert(0,'/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports_scripts')
import net
u=sys.argv[1]; pat=sys.argv[2] if len(sys.argv)>2 else '.'
h=net.get(u)
for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',h,re.S|re.I):
    href=urllib.parse.urljoin(u,m.group(1)); t=re.sub(r'<[^>]+>|\s+',' ',m.group(2)).strip()
    if re.search(pat,href+' '+t,re.I): print(t[:90],'|',href)
