# quick check: parse OCR texts and compare totals with STATEAFF current values
import sys, json, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import parse
src = json.load(open(os.path.join(os.path.dirname(__file__), '..', '..', 'app', 'data', 'ka', 'STATEAFF.json')))
for f in sys.argv[1:]:
    b = os.path.basename(f)[:-4]; kind, num = b.split('_')[0], int(b.split('_')[1])
    cur = src[kind][str(num)]
    r = parse(open(f, errors='replace').read()); A = r['A']; B = r['B']
    assets = (A['movable'] or 0) + (A['immovable'] or 0)
    liab = (A['loans'] or 0) + (A['govt_dues'] or 0)
    print(f"{b:10} {r['lang']} en={r['en_hits']:4} assets {assets:>12} vs {cur['assets_rs']:>12} {'OK' if abs(assets-cur['assets_rs'])<=100 else 'XX'} | liab {liab:>11} vs {cur['liabilities_rs']:>11} {'OK' if abs(liab-cur['liabilities_rs'])<=100 else 'XX'} | pend B={B.get('pending')} A={A['framed_yes']+A['framed_no']} cur={cur['pending_cases']} fr={A['framed_yes']}/{cur['charges_framed']} conv={B.get('convictions')}/{cur['convictions']} disp={A['disputed']} | Bm={B.get('movable')} Bi={B.get('immovable_row')} Bl={B.get('loans')} Bg={B.get('govt')} {r['notes']}")
