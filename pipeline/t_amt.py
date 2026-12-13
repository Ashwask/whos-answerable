import sys;sys.path.insert(0,'.');import cag_findings as c
for t in ['years 2019','cost of ₹ 12.5 crore was','Rs. 4,500 lakh','` 23.45 crore','3.2 crore people','Rs 2019']:
  m=c.AMT.search(t);print(t,'->',m and m.groups())
