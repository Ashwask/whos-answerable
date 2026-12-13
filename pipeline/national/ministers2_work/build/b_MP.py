import json
S="/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad"
old=json.load(open(S+"/app/data/in/elected/MP.json"))["govt"]
P="https://mpvidhansabha.nic.in/16MINISTER_140726.pdf"
AIR="https://newsonair.gov.in/madhya-pradesh-general-administration-department-issues-notification-on-cabinet-reshuffle/"
cm=dict(old["cm"]); cm.update({"source":"https://mpvidhansabha.nic.in/16mantrimandal.htm","as_of":"2026-12-12"})
ms=[]
for m in old["ministers"]:
    m=dict(m)
    if m["name"]=="Mohan Yadav":
        m={"name":"Mohan Yadav","portfolio":"Chief Minister: General Administration; Home; Jail; Industrial Policy and Investment Promotion; Public Relations; Narmada Valley Development; Aviation; Mineral Resources; Public Service Management; Pravasi Bharatiya; Animal Husbandry and Dairy (from 14 Jul 2026, per All India Radio 15 Jul 2026); all departments not allotted to any other minister","source":P,"status":"official","as_of":"2026-07-15"}
    elif m["name"]=="Lakhan Patel":
        m={"name":"Lakhan Patel","portfolio":"MoS (Independent Charge): Anand (Happiness) Department","source":AIR,"status":"official","as_of":"2026-07-15"}
    else:
        m.update({"source":P,"status":"official","as_of":"2026-07-14"})
    ms.append(m)
assert len(ms)==31
note=("Council list and portfolios from the MP Vidhan Sabha official list linked on https://mpvidhansabha.nic.in/16mantrimandal.htm as 16MINISTER_140726.pdf (file named for 14-07-2026; it cites MP Gazette extraordinary notifications up to No.336 dated 04-12-2024, which removed Ramniwas Rawat), translated from Hindi; 31 members, same names and portfolios as the earlier 02-12-2024 list minus Rawat. "
"14 Jul 2026 change from All India Radio (15-07-2026, reporting the General Administration Department notification): Animal Husbandry and Dairy taken from Lakhan Patel and held by the CM; Patel keeps only the Anand department. The Vidhan Sabha PDF still shows Patel with Animal Husbandry and Dairy, so it predates that notification. Reported (news only, not applied as a row change): Take-Home Ration scheme moved from Panchayat to Women and Child Development. The GAD notification itself was not found online.")
json.dump({"cm":cm,"ministers":ms,"note":note},open(S+"/national/ministers2/MP.json","w"),ensure_ascii=False,indent=1)
