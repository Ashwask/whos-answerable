import json
J8="https://parliamentaryaffairs.assam.gov.in/sites/default/files/public_utility/Portfolio%202026%20Notification.pdf"
M14="https://parliamentaryaffairs.assam.gov.in/sites/default/files/public_utility/English%202026-05-14%20Portfolio%20HM%20785166.17-1_0.pdf"
COR="https://parliamentaryaffairs.assam.gov.in/sites/default/files/public_utility/document%20%281%29%20%282%29-1_0.pdf"
AIR="https://newsonair.gov.in/senior-bjp-leader-himanta-biswa-sarma-to-be-sworn-in-as-cm-of-assam-in-guwahati-today/"
def r(n,p,s,a): return {"name":n,"portfolio":p,"source":s,"status":"official","as_of":a}
m=[
r("Himanta Biswa Sarma","Chief Minister: Home and Political; PWD (Buildings and National Highway); PWD (Roads); Power; Information, Public Relations, Printing and Stationery; any other Department not allotted to any other Minister",J8,"2026-06-08"),
r("Rameswar Teli","Transformation and Development; Labour Welfare; Tea Tribes and Adivasi Welfare",M14,"2026-05-14"),
r("Atul Bora","Panchayat and Rural Development; Implementation of Assam Accord; Border Protection and Development; Excise",M14,"2026-05-14"),
r("Charan Boro","Transport; Welfare of Bodoland",M14,"2026-05-14"),
r("Ajanta Neog","Women and Child Development; Tourism",M14,"2026-05-14"),
r("Ashwini Ray Sarkar","Social Justice and Empowerment; Soil Conservation; Welfare of Minorities and Development",J8,"2026-06-08"),
r("Ashok Singhal","Health and Family Welfare; Medical Education and Research",J8,"2026-06-08"),
r("Bimal Borah","Cultural Affairs; Industries, Commerce and Public Enterprises; Act East Policy Affairs",J8,"2026-06-08"),
r("Biswajit Daimary","Handloom, Textiles and Sericulture; Sports and Youth Welfare; Skill, Employment and Entrepreneurship; Indigenous and Tribal Faith and Culture",J8,"2026-06-08"),
r("Jayanta Mallabaruah","Finance; Environment, Forest and Climate Change; Mines and Minerals",COR,"2026-06-29"),
r("Kaushik Rai","Food, Public Distribution and Consumer Affairs; Housing and Urban Affairs; Cooperation",J8,"2026-06-08"),
r("Keshab Mahanta","Revenue and Disaster Management; Science and Technology; General Administration",COR,"2026-06-29"),
r("Krishnendu Paul","Public Health Engineering; Hill Areas; Barak Valley Development",J8,"2026-06-08"),
r("Nilima Devi","Animal Husbandry and Veterinary; Fishery",J8,"2026-06-08"),
r("Pijush Hazarika","Agriculture; Irrigation; Parliamentary Affairs",J8,"2026-06-08"),
r("Ranoj Pegu","School Education; Higher Education; Tribal Affairs (Plain); Information Technology",J8,"2026-06-08"),
r("Susanta Borgohain","Water Resources; Judicial",J8,"2026-06-08"),
]
g={"cm":{"name":"Himanta Biswa Sarma","party":"BJP","since":"2026-05-12","source":AIR,"status":"official","as_of":"2026-05-12"},
"ministers":m,
"note":"All rows from Governor's orders published by the Assam Parliamentary Affairs Department (parliamentaryaffairs.assam.gov.in, 'Minister's Portfolio Allocation / Reallocation' list, checked 2026-12-12): No.PARL.785166/17 dated 14-05-2026 (4 ministers sworn in 12 May), No.PARL.785166/23 dated 08-06-2026 (CM plus 12 ministers inducted 5 June; supersedes the 16-05-2026 interim order giving Parliamentary Affairs to Atul Bora) and Corrigendum No.PARL.785166/25 dated 29-06-2026 (renames Mallabaruah's 'Environment and Forest' to 'Environment, Forest and Climate Change' and Mahanta's 'Science, Technology and Climate Change' to 'Science and Technology'). No later reallocation listed on that page. CM oath 12 May 2026 per All India Radio (newsonair.gov.in); the assam.gov.in Council of Ministers page shows 'No Content found'. 17 members incl. CM."}
json.dump(g,open("/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/ministers2/AS.json","w"),ensure_ascii=False,indent=1)
