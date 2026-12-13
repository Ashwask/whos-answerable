import json
D="2026-12-12"
def M(src,st,asof,rows): return [{"name":n,"portfolio":p,"source":src,"status":st,"as_of":asof} for n,p in rows]
out={}
# Sikkim
s="https://sikkim.gov.in/uploads//Notifications/Portfolio_of_Council_of_Ministers_58_20240621.pdf"
out["SK"]={"cm":{"name":"Prem Singh Tamang (Golay)","party":"Sikkim Krantikari Morcha","since":"2024-06-10","source":s,"status":"official"},
"ministers":M(s,"official","2024-06-12",[
("Prem Singh Tamang (Golay)","Chief Minister; Home; Finance; Planning and Development; Personnel; Power; Excise; Land Revenue and Disaster Management; Transport; Information and Public Relations; Information Technology; Skill Development; departments not allotted to other Ministers"),
("Sonam Lama","Public Health Engineering; Water Resources; Ecclesiastical"),
("Arun Kumar Upreti","Rural Development; Cooperation"),
("Samdup Lepcha","Social Welfare; Women and Child Development; Printing and Stationery"),
("Bhim Hang Limboo","Buildings and Housing; Labour"),
("Bhoj Raj Rai","Urban Development; Food and Civil Supplies"),
("G.T. Dhungel","Health and Family Welfare; Culture"),
("Puran Kumar Gurung","Agriculture; Horticulture; Animal Husbandry and Veterinary Services; Fisheries Development"),
("Pintso Namgyal Lepcha","Forest and Environment; Mines and Geology; Science and Technology"),
("Nar Bahadur Dahal","Roads and Bridges"),
("Raju Basnet","Education; Sports and Youth Affairs; Law; Parliamentary Affairs"),
("Tshering Thendup Bhutia","Tourism and Civil Aviation; Commerce and Industries")]),
"note":"Latest official portfolio order found is Governor's order dated 2024-06-12 (Home Dept notification 47/Home/2024). No later reallocation found in searches; verify for 2025/2026 changes. CM 'since' is the 2024 swearing-in of the second term (first took office 2019-05-27)."}
# Tamil Nadu
s="https://www.oneindia.com/tamil-nadu-cabinet-ministers-list/"
tn=[("C. Joseph Vijay","Chief Minister; Public; General Administration; IAS; IPS; IFS; District Revenue Officers; Police; Home; Special Programme Implementation; Women Welfare; Youth Welfare; Welfare of Children, Aged, Differently Abled Persons; Municipal Administration; Urban and Water Supply"),
("N. Anand","Rural Development and Water Resources"),("Aadhav Arjuna","Public Works and Sports Development"),
("K.G. Arunraj","Health, Medical Education and Family Welfare"),("K.A. Sengottaiyan","Revenue and Disaster Management"),
("P. Venkataramanan","Food and Civil Supplies"),("R. Nirmalkumar","Energy Resources and Law"),
("Rajmohan","School Education, Tamil Development, Information and Publicity"),("T.K. Prabhu","Natural Resources"),
("S. Keerthana","Industries"),("Srinath","Fisheries and Fishermen Welfare"),("S. Kamali","Animal Husbandry"),
("C. Vijayalakshmi","Milk and Dairy Development"),("R.V. Ranjithkumar","Forests"),("Vinoth","Agriculture and Farmers Welfare"),
("Rajeev","Environment and Climate Change"),("B. Rajkumar","Housing and Urban Development"),("V. Gandhiraj","Co-operation"),
("P. Mathan Raja","MSMEs, Rural, Cottage and Small Industries"),("K. Jegadeshwari","Social Welfare and Women Empowerment"),
("S. Rajesh Kumar","Tourism"),("M. Vijay Balaji","Handlooms, Textiles and Khadi"),("D. Logesh Tamilselvan","Commercial Taxes and Registration"),
("A. Vijay Tamilan Parthiban","Transport"),("Ramesh","Hindu Religious and Charitable Endowments"),("P. Viswanathan","Higher Education"),
("R. Kumar","Artificial Intelligence, Information Technology and Digital Services"),("K. Thennarasu","Non-Resident Tamils Welfare"),
("V. Sampath Kumar","Backward Classes Welfare"),("J. Mohamed Farvas","Labour Welfare and Skill Development"),
("D. Sarathkumar","Human Resources Management"),("N. Marie Wilson","Finance, Planning and Development; Pensions and Pensionary Benefits"),
("K. Vignesh","Prohibition and Excise"),("Vanni Arasu (VCK)","Social Justice, Adi Dravidar Welfare and Hill Tribes"),
("A.M. Shahjahan (IUML)","Minorities Welfare and Wakf Board")]
out["TN"]={"cm":{"name":"C. Joseph Vijay","party":"Tamilaga Vettri Kazhagam (TVK)","since":"2026-05-10","source":"https://www.dtnext.in/news/tamilnadu/cm-vijay-allocates-portfolios-after-cabinet-expansion-creates-ai-portfolio","status":"reported"},
"ministers":M(s,"reported",D,tn),
"note":"Full list from Oneindia ministers page (undated); cross-checked against DT Next 2026-05-21 (expansion of 23, Marie Wilson Finance, Sengottaiyan to Revenue) and ThePrint 2026-05-22 (IUML/VCK inductions). Reports in Jul 2026 of a possible reshuffle (two or three ministers to be dropped) were not confirmed in searches; verify against Lok Bhavan Chennai press releases or TN Gazette. Official TN portal page not reachable."}
# Telangana
s="https://www.telangana.gov.in/government/council-of-ministers/"
out["TS"]={"cm":{"name":"Anumula Revanth Reddy","party":"Indian National Congress","since":"2023-12-07","source":s,"status":"official"},
"ministers":M(s,"official",D,[
("Anumula Revanth Reddy","Chief Minister; Municipal Administration and Urban Development; General Administration; Law and Order; all other unallocated portfolios"),
("Bhatti Vikramarka Mallu","Deputy Chief Minister; Finance and Planning; Energy"),
("Nalamada Uttam Kumar Reddy","Irrigation and CAD; Food and Civil Supplies"),
("Damodar Rajanarasimha","Health, Medical and Family Welfare; Science and Technology"),
("Komatireddy Venkat Reddy","Roads and Buildings; Cinematography"),
("Duddilla Sridhar Babu","Information Technology, Electronics and Communications; Industries and Commerce; Legislative Affairs"),
("Ponguleti Srinivas Reddy","Revenue and Housing; Information and Public Relations"),
("Ponnam Prabhakar","Transport; BC Welfare"),
("D. Anasuya Seethakka","Panchayat Raj and Rural Development (including Rural Water Supply); Women and Child Welfare"),
("Tummala Nageswara Rao","Agriculture, Marketing, Co-operation, and Handlooms and Textiles"),
("Jupally Krishna Rao","Prohibition and Excise; Tourism and Culture and Archaeology"),
("Gaddam Vivek Venkat Swamy","Labour, Employment, Training and Factories; Mines and Geology"),
("Adluri Laxman Kumar","Scheduled Castes Development; Tribal Welfare; Empowerment of Persons with Disabilities, Senior Citizens and Transgender Persons"),
("Vakiti Srihari","Animal Husbandry, Dairy Development and Fisheries; Sports and Youth Services"),
("Mohammed Azharuddin","Minorities Welfare; Public Enterprises")]),
"note":"Official page shows no last-updated date; it omits Konda Surekha, consistent with her reported removal on 2026-09-03 (ThePrint). Reshuffle speculation in Nov 2026 not confirmed."}
# Tripura
s="https://tripura.gov.in/council-ministers"
out["TR"]={"cm":{"name":"Manik Saha","party":"Bharatiya Janata Party","since":"2023-03-08","source":s,"status":"official"},
"ministers":M(s,"official","2025-07-15",[
("Manik Saha","Chief Minister; Health and Family Welfare; PWD; departments not allocated to any Minister"),
("Ratan Lal Nath","Power; Agriculture and Farmers' Welfare; Law (Parliamentary Affairs); Election"),
("Pranajit Singha Roy","Finance; Planning and Coordination; Information Technology"),
("Santana Chakma","Industries and Commerce; Jail (Home); Welfare of OBCs"),
("Sushanta Chowdhury","Food, Civil Supplies and Consumer Affairs; Transport; Tourism"),
("Tinku Roy","Youth Affairs and Sports; Social Welfare and Social Education; Labour"),
("Bikash Debbarma","Tribal Welfare; Handloom, Handicrafts and Sericulture; Statistics"),
("Sudhangshu Das","Welfare of Scheduled Castes; Animal Resource Development; Fisheries"),
("Sukla Charan Noatia","Cooperation; Tribal Welfare (TRP and PTG); Welfare of Minorities"),
("Animesh Debbarma","Forest; General Administration (Printing and Stationery); Science, Technology and Environment"),
("Kishor Barman","Panchayat; Higher Education; G.A. (Political)"),
("Brishaketu Debbarma","Minister of State; Industries and Commerce")]),
"note":"Official page last updated 2025-07-15 (site updated 2026-12-09). CM since 2023-03-08 is the second-term swearing-in (first took office 2022-05-15). Page does not list Home under CM though news reports say he holds it."}
# UP
s="https://newsonair.gov.in/up-cm-yogi-adityanath-allocates-portfolios-to-newly-inducted-and-promoted-ministers/"
out["UP"]={"cm":{"name":"Yogi Adityanath","party":"Bharatiya Janata Party","since":"2022-03-25","source":s,"status":"reported"},
"ministers":M(s,"reported","2026-05-18",[
("Bhupendra Chaudhary","Cabinet Minister; Micro, Small and Medium Enterprises"),
("Manoj Kumar Pandey","Cabinet Minister; Food and Civil Supplies"),
("Ajit Pal Singh","Minister of State (Independent Charge); Food Security and Drug Administration; Political Pension"),
("Somendra Tomar","Minister of State (Independent Charge); Sainik Kalyan and Prantiya Raksha Dal"),
("Krishna Paswan","Minister of State; Animal Husbandry and Dairy Development"),
("Surendra Diler","Minister of State; Revenue"),
("Hansraj Vishwakarma","Minister of State; attached to MSME"),
("Kailash Rajput","Minister of State; Energy and Additional Energy Sources")]),
"note":"PARTIAL: only the 8 ministers inducted or promoted on 2026-05-10 (portfolios 2026-05-18) are recorded. Council is at the maximum of 60 (23 Cabinet, 16 MoS independent charge, 21 MoS). UP assembly 'Council of Ministers' page is stale (2022 list, includes Jitin Prasad) and up.gov.in page errored, so the rest were not recorded. CM 'since' is the second-term swearing-in (first took office 2017-03-19)."}
# Uttarakhand
s="https://newsable.asianetnews.com/india/uttarakhand-cm-dhami-allocates-portfolios-keeps-18-key-departments-articleshow-ken96zt"
out["UK"]={"cm":{"name":"Pushkar Singh Dhami","party":"Bharatiya Janata Party","since":"2022-03-23","source":s,"status":"reported"},
"ministers":M(s,"reported","2026-03-22",[
("Pushkar Singh Dhami","Chief Minister; retains 18 departments including General Administration, Home, Personnel, Vigilance, Finance, Appointment and Training, Information and Public Relations"),
("Khajan Das","Social Welfare; Minority Welfare; Student Welfare; Language"),
("Madan Kaushik","Panchayati Raj; Disaster Management and Rehabilitation; AYUSH and AYUSH Education; Reorganization; Census"),
("Bharat Singh Chaudhary","Village Development; Small and Micro Enterprises; Khadi and Village Industries"),
("Pradeep Batra","Transport; Information Technology; Science and Technology; Biotechnology"),
("Ram Singh Kaida","Urban Development; Environmental Conservation and Climate Change; Watershed Management")]),
"note":"PARTIAL: five ministers inducted 2026-03-20 with portfolios finalised 2026-03-22. Continuing ministers (reported as including Satpal Maharaj, Ganesh Joshi, Dhan Singh Rawat, Subodh Uniyal, Rekha Arya, Saurabh Bahuguna) and their post-expansion portfolios were not confirmed from a single current source; Dynamite News 2026-03-22 reports Health moved to Subodh Uniyal and Rural Development moved from Ganesh Joshi. Official uk.gov.in council page returned 404. CM 'since' is the second-term swearing-in (first took office 2021-07-04)."}
# West Bengal
s="https://theprint.in/india/governance/west-bengal-cabinet-portfolios-swapan-gets-finance-tapas-roy-industry-cm-suvendu-keeps-home-land/2956201/"
wb=M(s,"reported","2026-06-10",[
("Suvendu Adhikari","Chief Minister; Home (and Hill Affairs); Land and Land Reforms; Power; Information and Cultural Affairs; Personnel and Administrative Reforms"),
("Swapan Dasgupta","Finance"),
("Nisith Pramanik","Water Resources Investigation and Development; North Bengal Development"),
("Agnimitra Paul","Urban Development and Municipal Affairs"),
("Malati Rava Roy","Minister of State (Independent Charge); Women and Child Development; Social Welfare; Self Help Group and Self Employment; Programme Monitoring"),
("Dipak Barman","School Education; Housing; Micro, Small and Medium Enterprises and Textiles"),
("Jagannath Chattopadhyay","Higher Education; Technical Education"),
("Sharadwat Mukherjee","Health"),
("Tapas Roy","Industry, Commerce and Enterprises; Public Enterprises and Industrial Reconstruction; Non-Conventional and Renewable Energy Sources"),
("Shankar Ghosh","Parliamentary Affairs; Tourism"),
("Manoj Kumar Oraon","Forests; Environment"),
("Arjun Singh","Labour; Transport"),
("Gouri Sankar Ghosh","Backward Classes Welfare; Mass Education Extension and Library Services"),
("Arup Kumar Das","Irrigation and Waterways"),
("Ajay Kumar Poddar","Public Health Engineering; Public Works"),
("Dudh Kumar Mondal","Agriculture"),
("Joyel Murmu","Minister of State; Tribal Development; Irrigation and Waterways"),
("Anandamay Barman","Minister of State; Transport; Finance")])
wb.append({"name":"Dilip Ghosh","portfolio":"Panchayats and Rural Development","source":"https://www.indiatvnews.com/west-bengal/news-west-bengal-cabinet-portfolio-suvendu-adhikari-dilip-ghosh-gets-panchayat-agnimitra-paul-made-nishit-pramanik-khudiram-tudu-ashok-kirtania-2026-05-11-1040718","status":"reported","as_of":"2026-05-11"})
out["WB"]={"cm":{"name":"Suvendu Adhikari","party":"Bharatiya Janata Party","since":"2026-05-09","source":"https://www.businesstoday.in/india/story/bjps-first-west-bengal-cabinet-here-are-the-5-key-portfolio-allocations-in-suvendu-adhikaris-govt-530966-2026-05-12","status":"reported"},
"ministers":wb,
"note":"PARTIAL: council is 41 (5 sworn in 2026-05-09, 35 more on 2026-06-01). Portfolios for all were allocated 2026-06-10 but ThePrint names only the 18 above; Dilip Ghosh portfolio is from the May allocation (reported as continuing in June). Ashok Kirtania, Kshudiram Tudu, Koushik Chowdhury (reported MoS School Education) and others not recorded. MoS entries overlapping cabinet portfolios (Finance, Transport, Irrigation) are as reported, likely attached. No later reshuffle found."}
# Delhi
s="https://delhiassembly.delhi.gov.in/sites/default/files/dlas/gazette/261203_4.pdf"
out["DL"]={"cm":{"name":"Rekha Gupta","party":"Bharatiya Janata Party","since":"2025-02-20","source":s,"status":"official"},
"ministers":M(s,"official","2025-02-20",[
("Rekha Gupta","Chief Minister; General Administration; Services; Finance; Revenue; Women and Child Development; Land and Building; Public Relations; Vigilance; Administrative Reforms; Planning; portfolios not allotted to any other Minister"),
("Parvesh Sahib Singh","Public Works Department; Legislative Affairs; Irrigation and Flood Control; Water; Gurudwara Elections"),
("Ashish Sood","Home; Power; Urban Development; Education; Higher Education; Training and Technical Education"),
("Manjinder Singh Sirsa","Industries; Food and Supplies; Environment, Forest and Wildlife"),
("Ravinder Singh (Indraj)","Social Welfare; SC and ST Welfare; Cooperative; Elections"),
("Kapil Mishra","Law and Justice; Labour; Employment; Development; Art, Culture and Language; Tourism"),
("Pankaj Kumar Singh","Health and Family Welfare; Transport; Information and Technology")]),
"note":"Delhi Gazette Extraordinary No. 61 dated 2025-02-20 (Hindi; portfolios translated). No 2026 reshuffle found in searches."}
# Puducherry
s="https://styandptg.py.gov.in/2026/AUGUST/EXTRAORDINARYPART-I/139-PART-I%20dated%2005-08-2026.pdf"
out["PY"]={"cm":{"name":"N. Rangasamy","party":"All India N.R. Congress (AINRC)","since":"2026-05-13","source":s,"status":"official"},
"ministers":M(s,"official","2026-08-05",[
("N. Rangasamy","Chief Minister; Confidential and Cabinet; Planning and Finance; Personnel and Administrative Reforms; Cooperation; Revenue and Excise; General Administration; Health and Family Welfare; Hindu Religious Institutions; Wakf Board; Local Administration; Urban Basic Services; Transport; Science, Technology and Environment; Town and Country Planning; Information and Publicity; Fire Services; other unallocated subjects"),
("A. Namassivayam","Home Minister; Home; Animal Husbandry and Animal Welfare; Forest and Wild Life; Electricity; Education including Collegiate Education; Law"),
("Malladi Krishna Rao","Public Works; Tourism and Civil Aviation; Fisheries and Fishermen Welfare; Port; Industries and Commerce; Labour and Employment"),
("P. Rajavelu","Adi Dravidar Welfare; Art and Culture; Housing; Information Technology; Economics and Statistics; Stationery and Printing"),
("V. P. Sivakolundhu","Civil Supplies and Consumer Affairs; Social Welfare; Backward Class Welfare; Women and Child Development; Minority Affairs"),
("G.N.S. Rajasekaran","Agriculture and Farmers Welfare; Sports and Youth Affairs; DRDA; Community Development; Rural Development; Sainik Welfare")]),
"note":"Gazette of Puducherry Extraordinary Part I No. 139, G.O. Ms. No. 69 dated 2026-08-05. CM swearing-in date per AIR News (newsonair.gov.in)."}
# J&K
s="https://www.newkerala.com/news/a/jk-l-g-allots-portfolios-ministers-omar-abdullahs-recommendation-563.htm"
out["JK"]={"cm":{"name":"Omar Abdullah","party":"Jammu and Kashmir National Conference","since":"2024-10-16","source":s,"status":"reported"},
"ministers":M(s,"reported","2026-10-28",[
("Omar Abdullah","Chief Minister; Tourism and all unallocated departments"),
("Surinder Kumar Choudhary","Deputy Chief Minister; Public Works (Roads and Buildings); Industries and Commerce; Labour and Employment; Skill Development"),
("Ali Mohammad Sagar","Revenue; Power Development; Law, Justice and Parliamentary Affairs; Disaster Management, Relief, Rehabilitation and Reconstruction; Election"),
("Sakeena Masood (Itoo)","Health and Medical Education; Social Welfare"),
("Javed Ahmad Rana","Food, Civil Supplies and Consumer Affairs; Tribal Affairs; Transport"),
("Javid Ahmad Dar","Agriculture Production; Finance; Mining; Cooperatives"),
("Mir Saifullah","Planning and Monitoring; Culture; Youth Services and Sports; ARI and Trainings"),
("Shamim Firdous","School Education; Higher Education; Jal Shakti"),
("Altaf Ahmad Wani (Kaloo)","Forest, Ecology and Environment; Rural Development and Panchayati Raj")]),
"note":"Council expanded 2026-10-27 to the cap of 9; LG allocation order 2026-10-28 (IANS via NewKerala; UNI corroborates Choudhary and Sagar). Satish Sharma not in the new list. Official jk.gov.in unreachable."}
out["_ut_administrators"]={
"AN":{"name":"Dinesh Sharma","post":"Lieutenant Governor","since":None,"source":"https://newsonair.gov.in/president-murmu-appoints-dr-dinesh-sharma-as-lg-of-andaman-and-nicobar-islands/","status":"reported","as_of":"2026-09-06"},
"CH":{"name":"Gulab Chand Kataria","post":"Administrator","since":"2024-07-31","source":"https://punjabrajbhavan.gov.in/","status":"official","as_of":"2026-12-10"},
"DD":{"name":"Praful Khoda Patel","post":"Administrator","since":"2020-01-26","source":"https://ddd.gov.in/","status":"official","as_of":D},
"LA":{"name":"Vinai Kumar Saxena","post":"Lieutenant Governor","since":"2026-03-13","source":"https://ladakh.gov.in/shri-saxena-set-to-take-oath-as-new-lg-of-ladakh-on-13th-march-shri-saxena-succeeds-shri-kavinder-gupta-as-4th-lg-of-ut-ladakh/","status":"official","as_of":"2026-03-13"},
"LD":{"name":"Praful Khoda Patel","post":"Administrator","since":"2020-12-05","source":"https://lakshadweep.gov.in/","status":"official","as_of":D},
"_note":"AN: appointed by President ~2026-09-05 succeeding Adm D K Joshi (retd); effective on assuming charge, assumption date not verified (andaman.gov.in unreachable). CH: Governor of Punjab is ex officio Administrator of Chandigarh; Raj Bhavan site shows activity to 2026-12-10. LD: Praful Patel holds additional charge. For reference (UTs with legislature): Delhi LG Taranjit Singh Sandhu (appointed March 2026), J&K LG Manoj Sinha, Puducherry LG K. Kailashnathan."}
txt=json.dumps(out,ensure_ascii=False,indent=1)
assert "—" not in txt and "–" not in txt
open("/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/elected/tmp_govts_C.json","w").write(txt)
for k,v in out.items():
  if k!="_ut_administrators": print(k,v["cm"]["name"],len(v["ministers"]))
