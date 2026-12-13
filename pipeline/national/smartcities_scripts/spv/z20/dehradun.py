import sys; sys.path.insert(0,'.')
from c20 import *
src="https://cag.gov.in/webroot/uploads/download_audit_report/2025/Report-No.-05-Smart-Cities-UK---19-11-2025-signed-069b02aa24e1a16.54541284.pdf"
# title, area, outlay crore, agency, contract date, actual completion or None, under progress?
rows=[
("Doon Integrated Command and Control Centre (DICCC) including Bandwidth for DICCC Project","Pan City",307.83,"DSCL","22.07.2019","15.03.2022",0),
("Integrated Office Complex Green Building","ABD area",204.46,"CPWD","01.10.2019",None,1),
("Smart Roads","ABD area",190.54,"B&R and PWD","12.07.2019",None,1),
("City Investments to Innovate, Integrate and Sustain (CITIIS)","Pan City",58.50,"PWD","November 2022",None,1),
("Electric Buses","Pan City",41.56,"DSCL","04.03.2020","04.12.2022",0),
("Water supply Augmentation and Smart Meters","ABD area",32.59,"DSCL","16.12.2019",None,1),
("Integrated Sewerage Work","ABD area",28.41,"B&R and UJN","10.12.2019",None,1),
("Smart Water Management (SCADA)","Pan City",53.40,"DSCL","18.09.2020","31.03.2023",0),
("Smart Waste Vehicle","Pan City",21.28,"NND & UJS",None,None,0),
("Rejuvenation of Parade Ground","ABD area",20.87,"DSCL and PWD","30.10.2019","07.02.2023",0),
("Integrated Drainage Work","ABD area",16.27,"B&R and Irrigation Department","10.12.2019",None,1),
("Pedestrianisation of Paltan Bazaar","ABD area",13.10,"DSCL","10.12.2019","10.12.2022",0),
("Modern Doon Library","ABD area",12.33,"UPN","20.09.2019","31.01.2023",0),
("Smart School","ABD area",6.05,"DSCL","30.05.2019","01.11.2020",0),
("Façade rejuvenation of Platan Bazar","ABD area",4.79,"DSCL","14.11.2022",None,1),
("Water ATM","Pan City",1.98,"DSCL","20.02.2019","23.09.2021",0),
("Smart Toilet","Pan City",1.73,"DSCL","07.03.2019","03.09.2022",0),
("Creche Building","ABD area",0.90,"PWD","22.07.2021","04.01.2023",0),
("Digitization of Collectorate and CDO Office","ABD area",0.61,"Collectorate","21.09.2020","26.10.2020",0),
("Monumental Flag","ABD area",0.10,"DSCL","19.05.2020","19.12.2020",0),
("Smart Poles on PPP mode","Pan City",None,"PPP","14.01.2020",None,1),
("Citizen Engagement/ Outreach Project","ABD area",1.00,"DSCL",None,None,0),
]
P=[proj(t,src,cost=cr(f"{c} Cr") if c is not None else None,status="Under progress" if up else None,agency=ag,start=s,completion=comp,as_of="2023-03-31") for t,a,c,ag,s,comp,up in rows]
write("Dehradun","dehradun","UK","Dehradun Smart City Limited","http://smartcitydehradun.uk.gov.in/dscl/CitizenHome.html",P,[src],"SPV site timed out; 22 projects taken from CAG Report No. 5 of 2025 (Uttarakhand), Appendix 1.1, details as on 31 March 2023. cost_rs is sanctioned outlay, start is date of contract/MoU, completion is actual completion date; status filled only where the report says Under progress. No contractor names in this appendix.")
