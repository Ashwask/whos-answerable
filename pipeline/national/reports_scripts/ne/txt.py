import sys,re
sys.path.insert(0,'/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/reports_scripts')
import net
n=int(sys.argv[1])
for u in sys.argv[2:]:
    try: h=net.get(u)
    except Exception as e: print(u,'ERR',e); continue
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',h,flags=re.S|re.I)
    t=re.sub(r'<(td|th)[^>]*>',' | ',t,flags=re.I); t=re.sub(r'<(tr|br|p|li|h\d)[^>]*>','\n',t,flags=re.I)
    t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'[ \t\r]+',' ',t); t=re.sub(r'\n\s*\n+','\n',t)
    i=max(0,min([m.start() for m in re.finditer(r'crore|lakh|Rs\.?|₹|cost',t,re.I)] or [0])-300)
    print('=====',u); print(t[i:i+n])
