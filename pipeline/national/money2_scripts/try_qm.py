import sys, os, re, html
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../money_scripts'))
import pmgsy_ssrs as p
lay='/QualityMonitoringArea/QualityMonitoring/QMMonWorksDetailLayout'
L = p.layout(lay)
d = p.form_defaults(L); d.update({'StateCode':'17','Mast_State_Code':'17','StateName':'Karnataka','DistrictCode':'0','FrmMonth':'4','FrmYear':'2025','ToMonth':'11','ToYear':'2026','FromMonthName':'April','FromYearName':'2025','ToMonthName':'November','ToYearName':'2026'})
r = p.c.post(p.BASE + '/QualityMonitoringArea/QualityMonitoring/QMMonWorksDetailReport/', data=d, headers={"X-Requested-With":"XMLHttpRequest","Referer":p.BASE+lay})
print(r.status_code, r.text[:600])
m = re.search(r'src="(/MvcReportViewer\.aspx[^"]+)"', r.text)
if m:
    src=html.unescape(m.group(1)); print(src)
    csv, info = p.viewer_csv_async(src)
    open('money2/raw/pmgsy/qm_ka.csv','w').write(csv or '')
    print((csv or '')[:2500])
