import sys
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
u1="https://www.smartbhopal.city/projects.html"; u2="https://www.smartbhopal.city/abdprojects.html"
a=["Bio Gas Plant","Solar City Bhopal","Integrated Control and Command Centre ICCC","Public Bike Sharing System","Green and Blue Master Plan","Mayor Express","Bhopal Plus APP","Smart Pole and Intelligent Street light project","Intelligent Transport Management system","Bhopal Smart Parking","Area Based Development, TT Nagar","Automated Fare Collection and Surveillance Solution","Bhopal Smart Road","Adaptive reuse and Heritage conservation of Sadar Manzil","Bhopal City GIS"]
b=[("Government Housing Phase I","Housing"),("Government Housing Phase II","Housing"),("Commercial Complex, Signature Tower","Commercial"),("Dussera Maidan","Other"),("Haat Bazar","Commercial"),("Smart Road Network with Utility Tunnels","Road"),("Modular Rainwater Harvesting System","Other")]
P=[proj(t,u1) for t in a]+[proj(t,u2,sector=s) for t,s in b]
write("Bhopal","bhopal","MP","Bhopal Smart City Development Corporation Limited","https://www.smartbhopal.city",P,[u1,u2],
"Project names only from smartbhopal.city 'All Projects' and 'ABD Projects' pages (site banner dated 21 Jan 2021); no cost, status or contractor fields are published on these pages.")
