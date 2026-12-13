"""PMGSY OMMAS (pmgsy.dord.gov.in) public SSRS reports: layout form -> report POST -> viewer iframe -> CSV export (the page's own Export menu)."""
import re, html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from polite import Client
BASE = "https://pmgsy.dord.gov.in"
c = Client(interval=1.2, timeout=300)
def form_defaults(layout_html):
    d = {}
    for m in re.finditer(r'<input[^>]*>', layout_html):
        t = m.group(0); n = re.search(r'name="([^"]+)"', t); v = re.search(r'value="([^"]*)"', t)
        if n and 'type="button"' not in t: d[n.group(1)] = html.unescape(v.group(1)) if v else ""
    for m in re.finditer(r'<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>', layout_html, re.S):
        opts = re.findall(r'<option([^>]*)value="([^"]*)"', m.group(2))
        sel = [v for a, v in opts if "selected" in a]
        d[m.group(1)] = sel[0] if sel else (opts[0][1] if opts else "")
    return d
def layout(path):
    return c.get(BASE + path).text
def run(report_path, layout_html, overrides, referer):
    data = form_defaults(layout_html); data.update(overrides)
    r = c.post(BASE + report_path, data=data, headers={"X-Requested-With": "XMLHttpRequest", "Referer": BASE + referer})
    m = re.search(r'src="(/MvcReportViewer\.aspx[^"]+)"', r.text)
    if not m: return None, r.text[:500]
    src = html.unescape(m.group(1))
    return viewer_csv(src)
def viewer_csv(src):
    v = c.get(BASE + src).text
    m = re.search(r'"ExportUrlBase":"([^"]+)"', v)
    if not m: return None, "no export url"
    eu = m.group(1).replace("\\u0026", "&")
    e = c.get(BASE + eu + "CSV")
    return e.content.decode("utf-8-sig", errors="replace"), src
if __name__ == "__main__":
    lay, rep = sys.argv[1], sys.argv[2]
    ov = dict(a.split("=", 1) for a in sys.argv[3:])
    L = layout(lay); csv, info = run(rep, L, ov, lay)
    print(info); print((csv or "")[:2500])

def viewer_csv_async(src):
    """Large reports render async: the viewer page posts itself back with the async-load target (what its own script does)."""
    v = c.get(BASE + src).text
    m = re.search(r'"ExportUrlBase":"([^"]+)"', v)
    if not m:
        data = {}
        for t in re.findall(r'<input[^>]*>', v):
            n = re.search(r'name="([^"]+)"', t); val = re.search(r'value="([^"]*)"', t)
            if n: data[html.unescape(n.group(1))] = html.unescape(val.group(1)) if val else ""
        data["__EVENTTARGET"] = "ReportViewer$ctl09$Reserved_AsyncLoadTarget"; data["__EVENTARGUMENT"] = ""
        act = html.unescape(re.search(r'<form method="post" action="\./([^"]+)"', v).group(1))
        v = c.post(BASE + "/" + act, data=data, headers={"Referer": BASE + src}).text
        m = re.search(r'"ExportUrlBase":"([^"]+)"', v)
        if not m: return None, "no export url after postback: " + v[:300]
    eu = m.group(1).replace("\\u0026", "&")
    e = c.get(BASE + eu + "CSV")
    return e.content.decode("utf-8-sig", errors="replace"), src

def form_of(v):
    data = {}
    for t in re.findall(r'<input[^>]*>', v):
        n = re.search(r'name="([^"]+)"', t); val = re.search(r'value="([^"]*)"', t)
        if n: data[html.unescape(n.group(1))] = html.unescape(val.group(1)) if val else ""
    act = html.unescape(re.search(r'<form method="post" action="\./([^"]+)"', v).group(1))
    return act, data
def drill(v, param, referer):
    """Same postback the report's drill-through link makes (InvokeReportAction('Drillthrough', id))."""
    act, data = form_of(v)
    data.update({"__EVENTTARGET": "ReportViewer$ctl03", "__EVENTARGUMENT": "", "ReportViewer$ctl03$ctl00": "Drillthrough", "ReportViewer$ctl03$ctl01": param})
    return c.post(BASE + "/" + act, data=data, headers={"Referer": referer}).text
def export(v):
    m = re.search(r'"ExportUrlBase":"([^"]+)"', v)
    if not m: return None
    return c.get(BASE + m.group(1).replace("\\u0026", "&") + "CSV").content.decode("utf-8-sig", errors="replace")
def drills(v):
    return re.findall(r"InvokeReportAction\('Drillthrough','([^']+)'\)", v)
