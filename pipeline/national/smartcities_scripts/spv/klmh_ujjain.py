import sys
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
src = "https://ujjainsmartcity.com/wp-content/uploads/2023/03/USCL-All-Projects-2023.01.18-Completed.pdf"
rows = [
("Mahakaal Rudrasagar Integrated Development Approach MRIDA",249.14),
("Smart Road with underground ducting and Integrated Infrastructure Development, Laying of underground power supply cables and allied electrical infrastructure, drainage, water supply pipe lines including smart meters SCADA",53.00),
("Integrated Traffic Management System",35.28),
("Integrated Command and Control Centre",32.00),
("Construction of School Complex at Nutan School site under MRIDA project",29.11),
("24 X 7 Water Supply in ABD Area, Retrofitting of existing water supply pipe lines and allied infrastructure (In convergence with UMC)",20.00),
("LED Street Light 2",15.76),
("Construction of Olympic Size Swimming Pool and Sports complex",12.00),
("MRIDA, Construction of School at Ganesh Colony",10.00),
("Installation and maintenance of Living Green Walls and Rooftop Lawns in Buildings and Public Spaces in Ujjain and Mayur Van",7.43),
("Incubation Centre",7.31),
("Installation of 1.29 MW Power Solar Photovoltaic Plant at 3 water pumping stations",6.15),
("Construction of Open Surface Parking Shade with Solar PV System",5.51),
("Facade Lighting, Heritage Building",4.88),
("Water Treatment Plant 2 MLD, Pumping Station and Pipeline for Conveying of water from Narsinghghat, Kshipra River to Rudrasagar",3.47),
("Smart Classrooms",3.04),
("Mayur Van Phase II",3.00),
("Implementation, Management and Maintenance of Smart Classrooms in City of Ujjain",2.90),
("Supply, Installation and Maintenance of School Furniture including DLP of 3 Year for Nutan School, Sanskrit School, Ganesh Nagar School and Urdu School at Ujjain",2.82),
("Design, Supply, Installation, Integration, Testing, Commissioning and Including Operation and Maintenances of 5 Years of Dynamic RGB LED Facade Illumination of Shri Mahakaleshwar Temple and other structure located in the premises and remote monitor",2.60),
("Designing, Building, Testing, Commissioning, Operation, Maintenance and Management of CNG based Crematorium at Chakrateerth, Ujjain",2.16),
("Installation of 5TPD capacity Waste to Energy Biomethanation Power Plant including Operation and Maintenance",1.96),
("Design, Supply, Installation, Commissioning of Mechanical Screens, Conveyor Belt, Sluice Gates, and other Miscellaneous MEI works for Stormwater Outfall Junction Box R23, R18 at RudraSagar/Mahakal Corridor",1.77),
("Design, Supply, Installation, Commissioning and Maintenance for a period of 5 years of Rooftop Solar PV Power Plants of Grid Connected Net Metering on Turnkey basis along with associated Electrical Civil works on Roof of Nutan School, Ganesh Nagar",1.70),
("Procure, Supply, Maintenance of the Battery-Operated Vehicles (E Vehicle)",1.66),
("Conservation and Restoration of Mahakal Dwar and Revitalization of Pedestrian link near Mahakaleshwar Temple Precinct, Quick Win 1 (Part of existing MRIDA Phase II Project)",1.49),
("Conceptualization, Design, Engineering, Supply, Installation, Testing, Commissioning, and Integration of Sound System with Existing Facade lighting at Shri Mahakal Temple",0.70),
("Smart Solutions for Public Mobility and Municipal Vehicles",0.50),
("Clearing and removal of water hyacinth (Jal Kumbhi) from Rudra Sagar lake",0.50),
("Conducting Maa Kshipra Aarti and Malkhamb in Ujjain",0.46),
("Construction of She-Lounge in PPP (DBFOT)",0.37),
("Design Making Supply, Installation, Testing, Commissioning and Maintenance of water fountain with all Electrical and Plumbing Works at Lotus Pond, MRIDA at Ujjain",0.35)]
extra = {"Mahakaal Rudrasagar Integrated Development Approach MRIDA": None}
P = [proj(t, src, "2023-01-18", cost_rs=cr(c), status="Completed") for t, c in rows]
write("Ujjain", "ujjain", "MP", "Ujjain Smart City Limited", "https://ujjainsmartcity.com", P, [src],
 "32 completed projects with SCM cost (published in INR crore) from the USCL 'All Projects' PDF dated 2023-01-18 on ujjainsmartcity.com; ongoing projects and contractors per project are not tabulated in this list.")
