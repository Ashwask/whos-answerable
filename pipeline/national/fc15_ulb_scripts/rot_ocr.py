# re-OCR pages whose text looks like a rotated scan: try 90 and 270 degree rotations, keep the one with more table rows
import sys,os,re,subprocess,glob
from PIL import Image
pdf,outdir=sys.argv[1],sys.argv[2]
ROW=re.compile(r'^\W{0,4}\d{1,3}\W{0,4}[A-Za-z]{3,}.*\d[\d,]{5,}')
for f in sorted(glob.glob(outdir+'/p-*.txt')):
    t=open(f).read()
    if sum(1 for l in t.splitlines() if ROW.match(l))>=5 or re.search(r'Proceedings|ORDER',t): continue
    pg=int(re.search(r'p-(\d+)',f).group(1))
    tmp=outdir+f'/rot{pg}'
    subprocess.run(['pdftoppm','-r','300','-gray','-f',str(pg),'-l',str(pg),'-png',pdf,tmp],check=True)
    png=glob.glob(tmp+'*.png')[0]; best=(-1,'')
    for ang in (90,270):
        Image.open(png).rotate(ang,expand=True).save(tmp+'r.png')
        r=subprocess.run(['tesseract',tmp+'r.png','-','-l','eng','--psm','4'],capture_output=True,text=True).stdout
        n=sum(1 for l in r.splitlines() if ROW.match(l))
        if n>best[0]: best=(n,r)
    for x in glob.glob(tmp+'*.png'): os.remove(x)
    if best[0]>=3:
        open(f,'w').write(best[1]); print('rotated',f,best[0],flush=True)
