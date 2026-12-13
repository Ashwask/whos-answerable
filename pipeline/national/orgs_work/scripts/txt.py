import sys,re,html
for f in sys.argv[2:]:
    t=open(f,encoding='utf-8',errors='ignore').read()
    links=sorted(set(re.findall(r'(?:canonical|og:url)"[^>]*?(https?://[^"]+)"',t)))
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    s=html.unescape(re.sub(r'<[^>]+>',' ',t)); s=re.sub(r'\s+',' ',s)
    print('####',f,links); print(s[:int(sys.argv[1])]); print()
