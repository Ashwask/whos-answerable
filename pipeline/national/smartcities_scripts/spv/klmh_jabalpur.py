import sys
sys.path.insert(0, "/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national/smartcities_scripts/spv")
from klmh_common import *
u="https://jscljabalpur.org/projects.html"
names=["Incubation Center","Wright Town Stadium","Mini Sports Complex Shiv Nagar","Mini Sports Complex Shakti Nagar","MR4 Road","Open Air Theater Bhatouli","Gullaua Tal","Gandhi Library","Raja Gokuldas Dharmshala","Ghantaghar"]
P=[proj(n,u) for n in names]
write("Jabalpur","jabalpur","MP","Jabalpur Smart City Limited","https://jscljabalpur.org",P,[u],
"Project names only from the Projects page of jscljabalpur.org; no cost, status or contractor data published there.")
