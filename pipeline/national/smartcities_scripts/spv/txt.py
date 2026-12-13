import re,html,sys
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
s=re.sub(r'<script.*?</script>|<style.*?</style>','',s,flags=re.S)
t=html.unescape(re.sub(r'<[^>]+>','|',s)); t=re.sub(r'\s*\|[\s|]*','|',t)
a=int(sys.argv[2]) if len(sys.argv)>2 else 0
print(t[a:a+4000])
