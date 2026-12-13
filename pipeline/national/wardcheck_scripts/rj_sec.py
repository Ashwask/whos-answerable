import re,time,json,sys,requests,html
UA="whos-answerable-civic/0.1 (transparency research)"
S=requests.Session(); S.headers['User-Agent']=UA
URL='https://sec.rajasthan.gov.in/Winner_Runner.aspx?code=CEM'
P='ctl00$ContentPlaceHolder1$'
def form(t):
    d={}
    for m in re.finditer(r'<input[^>]*type="hidden"[^>]*>',t):
        n=re.search(r'name="([^"]+)"',m.group(0)); v=re.search(r'value="([^"]*)"',m.group(0))
        if n: d[n.group(1)]=html.unescape(v.group(1)) if v else ''
    sel={}
    for m in re.finditer(r'<select[^>]*name="([^"]+)"[^>]*>(.*?)</select>',t,re.S):
        opts=re.findall(r'<option([^>]*)value="([^"]*)"[^>]*>(.*?)</option>',m.group(2))
        sel[m.group(1)]=[(v,html.unescape(x).strip(),'selected' in a) for a,v,x in opts]
        cur=[v for a,v,x in opts if 'selected' in a]
        d[m.group(1)]=cur[0] if cur else (opts[0][1] if opts else '')
    for m in re.finditer(r'<input[^>]*type="radio"[^>]*>',t):
        if 'checked' in m.group(0):
            n=re.search(r'name="([^"]+)"',m.group(0)).group(1); d[n]=re.search(r'value="([^"]*)"',m.group(0)).group(1)
    return d,sel
def post(t,target,**over):
    d,_=form(t); d.update(over); d['__EVENTTARGET']=target; d['__EVENTARGUMENT']=''
    time.sleep(1.1); r=S.post(URL,data=d,timeout=90); return r.text
