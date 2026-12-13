import re,sys; sys.path.insert(0,'.')
from c20 import *
t=open('../../../smartcities/raw/spv_lucknow/completed.txt').read()
t=t[t.index('\nCompleted\nSr No.'):]
src="https://lucknowsmartcity.com/static_content/projects_Completed.jsp"
P=[]
for m in re.finditer(r'\n(\d+)\. \|(.*?)\|',t,re.S):
    title=m.group(2).strip()
    if title: P.append(proj(title,src,status="Completed"))
write("Lucknow","lucknow","UP","Lucknow Smart City Limited","https://lucknowsmartcity.com/",P,[src,"https://lucknowsmartcity.com/static_content/projects_Inprogress.jsp"],"Titles only from the SPV Completed projects page (status taken from the page heading); no cost or contractor published there. The Inprogress page table was empty on fetch.")
