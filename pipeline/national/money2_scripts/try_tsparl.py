import sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
import tsap
base='https://tender.telangana.gov.in'
t = tsap.home(base); tsap.go(base, 'mis-reports.html', t)
r = tsap.c.get(base + '/parliamentWiseReports.html', headers={'Referer': base + '/mis-reports.html'})
f = tsap.form_fields(r.text, 'ParliamentReportForm'); f.pop('mandalId', None)
f.update({'districId': sys.argv[1], 'mandalId': sys.argv[2]})
r2 = tsap.c.post(base + '/parliamentRepr.html', data=f, headers={'Referer': base + '/parliamentWiseReports.html'})
open('money2/raw/ts/parl_%s_%s.html' % (sys.argv[1].replace(',','_')[:20], sys.argv[2]), 'w').write(r2.text)
txt = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', r2.text, flags=re.S)
txt = re.sub(r'<[^>]+>', ' ', txt); txt = re.sub(r'\s+', ' ', txt)
print(r2.status_code, len(r2.text), txt[txt.find('S.No') if 'S.No' in txt else 0:][:3000])
