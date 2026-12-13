import json
S="/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad"
old=json.load(open(S+"/app/data/in/elected/AR.json"))["govt"]
P="https://arunachalpradesh.gov.in/cabinet-minister.php"
AIR="https://newsonair.gov.in/wp-content/uploads/2024/06/ita-eng-1.pdf"
cm=dict(old["cm"]); cm.update({"source":P,"status":"official","as_of":"2026-12-12"})
ms=[]
for m in old["ministers"]:
    m=dict(m)
    if m["name"]=="Pema Khandu":
        m={"name":"Pema Khandu","portfolio":"Chief Minister: all departments not assigned to the Deputy Chief Minister and other Cabinet Ministers","source":AIR,"status":"official","as_of":"2024-06-15"}
    ms.append(m)
note=("Membership is official: the Arunachal Pradesh state portal 'List of Cabinet Ministers' (https://arunachalpradesh.gov.in/cabinet-minister.php, page footer 'Last Updated: 12 Dec 2026') lists exactly these 12: Pema Khandu (CM), Chowna Mein (Deputy CM), Ojing Tasing, Kento Jini, Balo Raja, Mama Natung, Dasanglu Pul, Pasang Dorjee Sona, Gabriel Denwang Wangsu, Wangki Lowang, Nyato Dukam, Biyuram Wahge; so no change since June 2024. "
"Portfolios: the portal gives no portfolios and no official allocation order was found (assam-style Governor's order not on arunachalpradesh.gov.in, arunachalipr.gov.in gazette list or Who's Who; arunachalassembly.gov.in failed TLS verification, certificate expired, so not used). "
"The only official text is All India Radio Regional News Unit Itanagar bulletin of 15-06-2024 (https://newsonair.gov.in/wp-content/uploads/2024/06/ita-eng-1.pdf), which gives partial portfolios (Mein: Finance, Planning and Investment, Power; Sona: Education, Rural Works; Wahge: Health and Family Welfare; Lowang: Environment and Forests, Tirap Changlang Longding; Pul: Women and Child Development, Cultural Affairs, Science and Technology; CM keeps all unassigned departments). Those partial lists agree with the reported rows, which are kept unchanged (status reported) because they are fuller than the official text.")
g={"cm":cm,"ministers":ms,"note":note}
json.dump(g,open(S+"/national/ministers2/AR.json","w"),ensure_ascii=False,indent=1)
