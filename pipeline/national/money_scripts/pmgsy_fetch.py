"""Statewide PMGSY awarded works (package level) via Tend_Agr_DetailsReport -> Total 'Work Awarded' drill-through -> CSV export."""
import os, re, sys, json, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
import pmgsy_ssrs as p
OUT = os.path.join(os.path.dirname(__file__), "../money/raw/pmgsy/states"); os.makedirs(OUT, exist_ok=True)
STATES = {1:"Andaman And Nicobar",2:"Andhra Pradesh",3:"Arunachal Pradesh",4:"Assam",5:"Bihar",6:"Chandigarh",7:"Chhattisgarh",8:"Dadra And Nagar Haveli",9:"Daman And Diu",10:"Delhi",11:"Goa",12:"Gujarat",13:"Haryana",14:"Himachal Pradesh",15:"Jammu And Kashmir",16:"Jharkhand",17:"Karnataka",18:"Keralam",37:"Ladakh",19:"Lakshadweep",20:"Madhya Pradesh",21:"Maharashtra",22:"Manipur",23:"Meghalaya",24:"Mizoram",25:"Nagaland",26:"Odisha",27:"Puducherry",28:"Punjab",29:"Rajasthan",30:"Sikkim",31:"Tamil Nadu",36:"Telangana",32:"Tripura",33:"Uttar Pradesh",34:"Uttarakhand",35:"West Bengal"}
log = open(os.path.join(OUT, "fetch.log"), "a")
for sid, name in STATES.items():
    fn = f"{OUT}/awarded_{sid}.csv"
    if os.path.exists(fn): continue
    src = ("/MvcReportViewer.aspx?_r=%2fPMGSYCitizen%2fTend_Agr_DetailsReport&Level=2&State=" + str(sid) +
           "&District=0&Year=0&Collaboration=0&PMGSY=0&StateName=" + urllib.parse.quote(name) +
           "&DistName=0&LocalizationValue=en&PMGSYScheme=All&PropType=All&ProposalType=%25&Batch=0")
    try:
        v = p.c.get(p.BASE + src).text
        summ = p.export(v)
        if summ: open(f"{OUT}/summary_{sid}.csv", "w").write(summ)
        tot = [d for d in p.drills(v) if "R" not in d]
        if len(tot) < 3:
            print(sid, name, "no total drills", file=log, flush=True); open(fn, "w").write(""); continue
        aw = sorted(set(tot), key=lambda x: int(re.match(r"\d+", x).group()))[1]  # 2nd column group = Work Awarded
        v2 = p.drill(v, aw, p.BASE + src)
        csv = p.export(v2) or ""
        open(fn, "w").write(csv)
        print(sid, name, aw, len(csv.splitlines()), file=log, flush=True)
    except Exception as e:
        print(sid, name, "ERR", repr(e), file=log, flush=True)
