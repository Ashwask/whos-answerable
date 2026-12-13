"""Set the cache-busting version on every data URL in index.html so browsers fetch fresh data."""
import re,sys,datetime
v=datetime.date.today().strftime('%Y%m%d')+'w'
s=open('index.html').read()
n=len(re.findall(r'\?v=\d{8}[a-z]+',s))
s=re.sub(r'\?v=\d{8}[a-z]+','?v='+v,s)
open('index.html','w').write(s)
print('stamped',n,'urls with',v)
