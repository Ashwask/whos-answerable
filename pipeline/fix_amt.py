s=open('cag_findings.py').read()
old=[l for l in s.split('\n') if l.startswith('AMT = ')][0]
new='AMT = re.compile(r"(?:(?:₹|\\bRs\\.?|\\bINR|[`%&=])\\s*([\\d,]*\\d(?:\\.\\d+)?)\\s*(crore|lakh|lakhs|cr\\b|million|billion)?|([\\d,]*\\d(?:\\.\\d+)?)\\s*(crore)(?!\\s*(?:people|population|persons|households|beneficiaries|tonnes|litres|units)))")'
s=s.replace(old,new)
s=s.replace('''            f["amount_rs"] = to_rs(am.group(1), am.group(2))''','''            num, unit = (am.group(1), am.group(2)) if am.group(1) else (am.group(3), am.group(4))
            if unit or not re.match(r"(19|20)\\d\\d$", num):
                f["amount_rs"] = to_rs(num, unit)''')
open('cag_findings.py','w').write(s)
