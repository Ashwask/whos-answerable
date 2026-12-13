import re,os,time,sys,httpx
UA="whos-answerable-civic/0.1 (transparency research)"
c=httpx.Client(headers={"User-Agent":UA},timeout=60)
d=sys.argv[1]; seen=set(os.listdir(d)); q=set()
for f in os.listdir(d):
    q|=set(re.findall(r'chunk-[A-Z0-9]+\.js',open(os.path.join(d,f),errors='ignore').read()))
while q-seen:
    f=sorted(q-seen)[0]; seen.add(f)
    time.sleep(1.1); r=c.get("https://www.cityfinance.in/"+f)
    open(os.path.join(d,f),'w').write(r.text)
    q|=set(re.findall(r'chunk-[A-Z0-9]+\.js',r.text))
print(len(seen))
