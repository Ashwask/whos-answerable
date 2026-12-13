"""Replace em/en dashes (and minus-like dashes) with ASCII in every urban_money output json/md."""
import glob, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'urban_money')
TR = {chr(0x2014): ' - ', chr(0x2013): '-', chr(0x2012): '-', chr(0x2015): ' - ', chr(0x2212): '-', '\\u2014': ' - ', '\\u2013': '-', '\\u2212': '-'}
for f in glob.glob(f'{D}/*.json') + glob.glob(f'{D}/*.md'):
    s = open(f, encoding='utf-8').read(); n = sum(s.count(k) for k in TR)
    if n:
        for k, v in TR.items(): s = s.replace(k, v)
        open(f, 'w', encoding='utf-8').write(s); print(os.path.basename(f), n)
