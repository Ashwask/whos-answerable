import sys,re,html
t=open(sys.argv[1],encoding='utf-8',errors='ignore').read()
t=re.sub(r'(?is)<(script|style).*?</\1>','',t)
t=re.sub(r'(?i)</(tr|p|div|li|h\d)>|<br\s*/?>','\n',t)
t=re.sub(r'(?i)</t[dh]>',' | ',t)
t=html.unescape(re.sub(r'<[^>]+>','',t))
t=re.sub(r'[ \t]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
print(t)
