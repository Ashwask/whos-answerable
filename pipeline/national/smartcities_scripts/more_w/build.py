"""build.py CONFIG.json -> writes cities/<slug>.json. Config: city, slug, scp_txt, scp_url, scp_asof, scp_fix{sl_index:{title,cost_cr,sector}}, scp_drop[idx], extra[rows], scp_matched{idx: extra_row_index}, tried_not_found, extra_sources[]"""
import sys, json, subprocess, os
B = '/private/tmp/claude-501/-Users-ashwinkulkarni/30baadeb-61a7-4b8d-a1b0-66cf588e12c6/scratchpad/national'
cfg = json.load(open(sys.argv[1]))
T = json.load(open(B + '/smartcities/more/targets.json'))[cfg['city']]['totals']
rows = []
extra = cfg.get('extra', [])
def mk(**k):
    base = {"title": None, "sector": None, "cost_rs": None, "status": None, "agency": None, "contractor": None, "start": None,
            "completion": None, "source": None, "source_type": None, "evidence": None, "as_of": None, "also_in": [], "note": None}
    base.update(k); return base
for e in extra:
    rows.append(mk(**e))
if cfg.get('scp_txt'):
    scp = json.loads(subprocess.check_output(['python3', '-I', B + '/smartcities_scripts/more_w/scp_parse.py', cfg['scp_txt']]))
    for i, fx in cfg.get('scp_fix', {}).items():
        scp[int(i)].update(fx)
    for i, r in enumerate(scp):
        if i in cfg.get('scp_drop', []): continue
        m = cfg.get('scp_matched', {}).get(str(i))
        if m is not None:
            rows[m]['also_in'].append(cfg['scp_url'])
            rows[m]['note'] = ((rows[m]['note'] or '') + f" SCP proposal: '{r['title']}' Rs {r['cost_cr']} cr.").strip()
            continue
        rows.append(mk(title=r['title'], sector=r['sector'], cost_rs=int(round(r['cost_cr'] * 1e7)), status='proposed (SCP)',
                       source=cfg['scp_url'], source_type='scp', evidence='official', as_of=cfg.get('scp_asof'),
                       note='Smart City Proposal project list (NIUA SmartNet), via Internet Archive copy of ' + cfg['scp_url'].split('/',5)[5] + '; proposal cost, not sanctioned or awarded.'))
nonscp = [r for r in rows if r['source_type'] != 'scp']
cost = sum(r['cost_rs'] for r in rows if r['cost_rs'])
cost_ns = sum(r['cost_rs'] for r in nonscp if r['cost_rs'])
scp_n = len(rows) - len(nonscp)
gap = (f"{len(nonscp)} implemented/reported project rows (Rs {cost_ns/1e7:.2f} cr) against official {T['projects']} projects (Rs {T['cost_rs']/1e7:.2f} cr), "
       f"i.e. {100*len(nonscp)/T['projects']:.0f}% by count, {100*cost_ns/T['cost_rs']:.0f}% by cost. Plus {scp_n} SCP proposal rows (Rs {(cost-cost_ns)/1e7:.2f} cr) included as rows but flagged 'proposed (SCP)'; "
       "they are proposals and must not be counted as implemented. " + cfg.get('gap_extra', ''))
srcs = []
for r in rows:
    for u in [r['source']] + r['also_in']:
        if u and u not in srcs: srcs.append(u)
for u in cfg.get('extra_sources', []):
    if u not in srcs: srcs.append(u)
out = {"city": cfg['city'], "projects": rows,
       "reconciled": {"rows": len(rows), "cost_rs": cost, "official_total_projects": T['projects'], "official_total_cost_rs": T['cost_rs'],
                      "rows_non_scp": len(nonscp), "cost_rs_non_scp": cost_ns, "gap_note": gap},
       "source_urls": srcs, "tried_not_found": cfg.get('tried_not_found', '')}
s = json.dumps(out, ensure_ascii=False, indent=1)
assert '—' not in s and '–' not in s, 'dash found'
p = B + f"/smartcities/more/cities/{cfg['slug']}.json"
open(p, 'w').write(s)
print(cfg['slug'], 'rows', len(rows), 'with cost', sum(1 for r in rows if r['cost_rs']), 'cost cr', round(cost/1e7, 2), 'non-scp', len(nonscp), round(cost_ns/1e7, 2))
