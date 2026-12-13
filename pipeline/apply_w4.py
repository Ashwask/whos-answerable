import re
d='/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/'
s=open(d+'kumara-park.html').read()
ui=open(d+'w4_ui.js').read().replace('__W4DATA__',open(d+'w4data.js').read())
a=s.index('function street(id){'); b=s.index('// ---------- Router ----------')
newstreet=open(d+'street_fn.js').read()
s=s[:a]+ui+'\n'+newstreet+'\n'+s[b:]
m=re.search(r'const STREETS = \{.*?\n\};',s,re.S)
s=s.replace(m.group(0),'''const STREETS = {
  west:{title:"Kumara Park West",ward:"Ward 4, Sampangirama Nagar",wardNo:4,ac:"Shivajinagar (162)",chain:"w4",other:"sesh",otherName:"Sheshadripuram Main Road (Ward 60)"},
  east:{title:"Kumara Park East",ward:"Ward 4, Sampangirama Nagar",wardNo:4,ac:"Shivajinagar (162)",chain:"w4",other:"sesh",otherName:"Sheshadripuram Main Road (Ward 60)"},
  sesh:{title:"Sheshadripuram Main Road",ward:"Ward 60, Seshadripuram",wardNo:60,ac:"Gandhi Nagar (164)",chain:"w60",other:"west",otherName:"Kumara Park (Ward 4)"}
};''')
m=re.search(r'const SEARCH = \[.*?\n\];',s,re.S)
s=s.replace(m.group(0),'''const SEARCH = [
  ["Kumara Park West","Ward 4 · Sampangirama Nagar","west"],
  ["West Park Road, Kumara Park West","Ward 4","west"],
  ["Upper Pipeline Road, Kumara Park West","Ward 4","west"],
  ["Railway Parallel Road, Kumara Park West","Ward 4","west"],
  ["Kumara Krupa Road","Ward 4","east"],
  ["Kumara Park East","Ward 4 · Sampangirama Nagar","east"],
  ["Shivananda Circle","Ward 4","east"],
  ["High Grounds","Ward 4","east"],
  ["Sampangirama Nagar","Ward 4","east"],
  ["Sheshadripuram Main Road","Ward 60 · Seshadripuram","sesh"]
];''')
s=s.replace('<p class="note">Prototype covers Kumara Park, Bengaluru only.</p>','<p class="note">Prototype covers Kumara Park (Ward 4) and Sheshadripuram Main Road (Ward 60), Bengaluru.</p>')
s=re.sub(r'<div class="card" style="border-color:var\(--amber\)"><div class="kicker">Ward conflict to resolve</div>.*?</p></div>','<div class="card" style="border-color:var(--green)"><div class="kicker">Ward question resolved</div><p style="margin:6px 0 0">On the official December 2025 ward map, Kumara Park West and East (East, West and North Park Roads, Upper Pipeline, Railway Parallel Road, Kumara Krupa Road, Shivananda Circle) are in <b>Ward 4, Sampangirama Nagar</b> (Shivajinagar). Sheshadripuram Main Road is in Ward 60. The older label "Kumara Park West = Ward 60" came from a third-party locality list.</p></div>',s,flags=re.S)
s=s.replace('<p class="note">Map data © OpenStreetMap contributors, ODbL.','<p class="note">Ward outlines on this map are volunteer-drawn OSM shapes; ward membership above was checked against the official map. Map data © OpenStreetMap contributors, ODbL.')
s=s.replace('<p class="headline">The people who sign off your street are unnamed</p><p>Ward engineers sanction works, measure them and certify contractor bills. Their names are not published for either Kumara Park ward.</p>',
 '<p class="headline">Division engineers, named from tender records</p><p>The officers who published Ward 4 tenders on KPPP: A S Mohammed Javeed (EE Shivajinagar, Oct 2024 to Mar 2026), Atif Mohamed H B (since May 2026), and before them Saifuddin, E Ramakrishnappa, K M Vasu and Maradi Rangappa T. Ward-level AE and AEE names are still not public.</p>')
open(d+'kumara-park.html','w').write(s)
open(d+'check.js','w').write(re.search(r'<script>(.*)</script>',s,re.S).group(1))
print('applied')
