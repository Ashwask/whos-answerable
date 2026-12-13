import re,sys,html
s=open(sys.argv[1],errors='ignore').read()
s=re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>',' ',s)
s=re.sub(r'(?s)<[^>]+>','\n',s)
s=html.unescape(s)
lines=[re.sub(r'\s+',' ',l).strip() for l in s.split('\n')]
out=[l for l in lines if len(l)>2]
print('\n'.join(out))
