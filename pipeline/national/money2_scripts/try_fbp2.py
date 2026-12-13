import sys, os, re, html
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../money_scripts'))
import pmgsy_ssrs as p
L = p.layout('/AccountArea/Account/FinalBillPaymentLayout')
d = p.form_defaults(L); d.update({'StateCode':'17','Agency':'8','AgencyName':'Karnataka Rural Roads Development Agency'})
r = p.c.post(p.BASE + '/AccountArea/Account/FinalBillPaymentReport/', data=d, headers={"X-Requested-With":"XMLHttpRequest","Referer":p.BASE+'/AccountArea/Account/FinalBillPaymentLayout'})
open('money2/raw/pmgsy/fbp_ka.html','w').write(r.text)
print(r.status_code, len(r.text)); print(r.text[:1500])
m = re.search(r'src="(/MvcReportViewer\.aspx[^"]+)"', r.text)
if m:
    csv, info = p.viewer_csv_async(html.unescape(m.group(1)))
    open('money2/raw/pmgsy/fbp_ka.csv','w').write(csv or '')
    print(info); print((csv or '')[:3000])
