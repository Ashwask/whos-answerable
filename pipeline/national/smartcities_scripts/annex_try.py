import sys,json
sys.path.insert(0,sys.argv[1]); from annex_parse import parse
for spec in json.load(open(sys.argv[2])):
    r=parse(spec['f'],**spec.get('a',{}))
    from collections import Counter
    print('==',spec['f'].split('/')[-1],len(r),round(sum(x['costs'][0] for x in r if x['costs']),2),Counter(x['city'] for x in r).most_common(8),Counter(x['tail'][:25] for x in r).most_common(4))
    for x in r[:2]+r[-1:]: print('   ',x['n'],x['city'],x['title'][:90],x['costs'],x['tail'][:30],x['sect'])
