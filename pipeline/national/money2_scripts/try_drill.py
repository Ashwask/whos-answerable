import sys, os, re, html
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../money_scripts'))
import pmgsy_ssrs as p
src = sys.argv[1]; idx = int(sys.argv[2]) if len(sys.argv)>2 else 0
v = p.c.get(p.BASE + src).text
if 'ExportUrlBase' not in v:
    act, data = p.form_of(v); data["__EVENTTARGET"] = "ReportViewer$ctl09$Reserved_AsyncLoadTarget"
    v = p.c.post(p.BASE + "/" + act, data=data, headers={"Referer": p.BASE + src}).text
ds = p.drills(v); print('drills', len(ds), ds[:30])
if ds:
    v2 = p.drill(v, ds[idx], p.BASE + src)
    print((p.export(v2) or '')[:3000]); print('drills2', p.drills(v2)[:20])
