import sys
sys.path.insert(0, "./work/national/smartcities_scripts/spv")
from klmh_common import *
u="https://assembly.mn.gov.in/user/pages/files/administrative-reports/AA%20Report%20MAHUD%202025-26.pdf"
names=["Integrated Command and Control Center (ICCC)","Development of Western Riverfront of Imphal River Phase I (Kangla Nongpok Torban)","Development of Mall Road (Thangal Lambi) in Thangal Bazar","Nongpok Thong (Bridge) of Kangla","App Based Cycle Sharing System","Development of ICCC building","Augmentation of Municipal Solid Waste Management equipment","GIS based property tax module","Development two-wheeler in the basement of Luxmi Market","Parking with 42 ECS and 70 two wheeler at 4 locations","Deployment of Battery Cars at Kangla","Development of street for people: Site A, Governor Road Between Johnston School and BT Park section; Site B, Turel Mapal (New Lambulane) Road (Connecting Nongpokthong)","Development of 500 TPD capacity Legacy waste processing Plant and processing at Lamdeng","Development of Four-wheeler and Two-wheeler parking at the basement of Ima Keithel I and III"]
P=[proj(n,u,agency="Imphal Smart City Limited") for n in names]
write("Imphal","imphal","MN","Imphal Smart City Limited",None,P,[u,"https://imphalsmartcitylimited.com/Ongoing_Projects.aspx"],
"Major project names from the Manipur MAHUD Annual Administrative Report 2025-26 (states 21 projects worth Rs 344.01 crore completed and 4 worth Rs 171.67 crore nearing completion, no per-project cost/status); former SPV site imphalsmartcitylimited.com returns 404 and smartnet.niua.org timed out.")
