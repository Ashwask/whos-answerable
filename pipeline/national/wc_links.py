import re,html,sys
t=open(sys.argv[1],errors='ignore').read()
pat=sys.argv[2] if len(sys.argv)>2 else r'(?i)election|निवडणूक|प्रभाग|ward'
seen=set()
for m in re.finditer(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>',t,re.S):
  s=html.unescape(re.sub(r'<[^>]+>|\s+',' ',m.group(2))).strip()
  if re.search(pat,m.group(1)+s) and m.group(1) not in seen: seen.add(m.group(1)); print('  ',m.group(1)[:140],'|',s[:80])
