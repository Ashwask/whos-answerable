#!/usr/bin/env python3
"""Build more/README.md from projects_more.json plus merge.py table (stdin)."""
import json, os, re, sys
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'smartcities', 'more')
d = json.load(open(os.path.join(B, 'projects_more.json')))
table = sys.stdin.read()
head = open(os.path.join(B, 'README_head.md')).read()
parts = [head, '\n## Per-city coverage (non-SCP = implemented, tendered or reported works; SCP = Smart City Proposal items, proposals only)\n', table]
tot = sum(len(v['projects']) for v in d.values()); ni = sum(v['reconciled']['rows_implemented_or_reported'] for v in d.values())
nscp = sum(v['reconciled']['scp_rows'] for v in d.values())
parts.append(f"\nTotals: {tot} rows across {sum(1 for v in d.values() if v['projects'])} of 28 cities; {ni} non-SCP rows, {nscp} SCP proposal rows; {sum(1 for v in d.values() for r in v['projects'] if r.get('contractor'))} rows name a contractor.\n")
parts.append('\n## Per-city notes: gap against official totals, and what could not be found\n')
for c, v in d.items():
    r = v['reconciled']
    parts.append(f"\n### {c} ({v['state_abbr']})\n- Gap: {r.get('gap_note') or 'none stated'}\n- Not found / failed: {v.get('tried_not_found') or 'none stated'}\n")
s = ''.join(parts)
s = re.sub('[‒–—―]', '-', s)
open(os.path.join(B, 'README.md'), 'w').write(s)
print(len(s))
