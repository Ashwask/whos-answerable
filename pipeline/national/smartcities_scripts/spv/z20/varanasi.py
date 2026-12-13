import json,sys; sys.path.insert(0,'.')
from c20 import *
d=json.load(open('../../../smartcities/raw/spv_varanasi/completed.json'))['data']['completedprojectJSON']
src="https://varanasismartcity.gov.in/api/ghat/readJsonFile1"
g=lambda p,k:(p.get(k) or [{}])[0].get('labelEn')
P=[proj(g(p,'heading'),src,cost=cr(g(p,'cost')),status="Completed") for p in d['paragraph'] if g(p,'heading')]
write("Varanasi","varanasi","UP","Varanasi Smart City Limited","https://varanasismartcity.gov.in/",P,["https://varanasismartcity.gov.in/",src],"Title and cost from the JSON the SPV homepage loads (POST tempname 'Completed Project') for its Completed Project section; status set from that section heading. No contractor or dates published.")
