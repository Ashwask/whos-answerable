import subprocess,re,time,json,sys,os
D=[("Bagalkote","bagalkot.nic.in","Sangappa"),("Ballari","ballari.nic.in","Nagendra"),("Belagavi","belagavi.nic.in","Roshan"),("Bengaluru Rural","bangalorerural.nic.in","Anuradha"),("Bengaluru Urban","bengaluruurban.nic.in","Kantharaju|Kantharaj"),("Bengaluru South (formerly Ramanagara)","bengalurusouth.nic.in","Gurukar"),("Bidar","bidar.nic.in","Shilpa"),("Chamarajanagar","chamrajnagar.nic.in","Shreeroopa|Sreeroopa"),("Chikkaballapur","chikkaballapur.nic.in","Prabhu"),("Chikkamagaluru","chikkamagaluru.nic.in","Meena"),("Chitradurga","chitradurga.nic.in","Ramya"),("Dakshina Kannada","dk.nic.in","Darshan"),("Davanagere","davanagere.nic.in","Gangadhara"),("Dharwad","dharwad.nic.in","Snehal"),("Gadag","gadag.nic.in","Sreedhara|Sridhara|Deputy Commissioner"),("Hassan","hassan.nic.in","Lathakumari|Latha"),("Haveri","haveri.nic.in","Danammanavar|Vijayamahantesh"),("Kalaburagi","kalaburagi.nic.in","Ikramulla|Shariff"),("Kodagu","kodagu.nic.in","Somashekar|Somashekhar"),("Kolar","kolar.nic.in","Ravi Kumar|Ravikumar"),("Koppal","koppal.nic.in","Itnal"),("Mandya","mandya.nic.in","Kumara|Dr\\.? ?Kumar"),("Mysuru","mysore.nic.in","Lakshmikant"),("Raichur","raichur.nic.in","Poovitha"),("Shivamogga","shivamogga.nic.in","Nittali"),("Tumakuru","tumkur.nic.in","Subha|Shubha"),("Udupi","udupi.nic.in","Swaroopa"),("Uttara Kannada","uttarakannada.nic.in","Bhoyar|Harshal"),("Vijayanagara","vijayanagara.nic.in","Mannikeri"),("Vijayapura","vijayapura.nic.in","Anandh"),("Yadgir","yadgir.nic.in","Pandve|Pandwe")]
UA='Mozilla/5.0 (Macintosh) accountability-research'
out={}
os.makedirs('raw/pdf',exist_ok=True)
def get(u,fn):
    c=subprocess.run(['curl','-sL','-m','45','-A',UA,'-o',fn,'-w','%{http_code}',u],capture_output=True,text=True).stdout
    time.sleep(1.5);return c
for dist,host,pat in D:
    pdfs={}
    log=[]
    for cat in ['announcements','recruitment','tenders','press-release','notices']:
        fn='raw/notices/'+host+'_'+cat+'.html'
        c=get(f'https://{host}/en/notice_category/{cat}/',fn);log.append((cat,c))
        if c!='200':continue
        t=open(fn,errors='ignore').read()
        for p in re.findall(r'(https://cdn\.s3waas\.gov\.in/[^"\']+/uploads/(2026)/(\d\d)/[^"\']+\.pdf)',t):
            if int(p[2])>=6: pdfs[p[0]]=p[2]
    cand=sorted(pdfs,key=lambda u:(pdfs[u],u),reverse=True)[:4]
    hits=[]
    for u in cand:
        fn='raw/pdf/'+re.sub(r'\W','_',u)[-60:]
        if get(u,fn)!='200':continue
        txt=subprocess.run(['pdftotext','-l','6',fn,'-'],capture_output=True,text=True).stdout
        txt=re.sub(r'\s+',' ',txt)
        m=re.search(pat,txt,re.I)
        hits.append({'url':u,'month':'2026-'+pdfs[u],'match':bool(m),'ctx':txt[max(0,m.start()-120):m.start()+120] if m else txt[:0]})
    out[dist]={'cats':log,'n_recent_pdfs':len(pdfs),'checked':hits}
    print(dist,log,len(pdfs),[(h['month'],h['match']) for h in hits],flush=True)
json.dump(out,open('scripts/notices_out.json','w'),indent=1,ensure_ascii=False)
