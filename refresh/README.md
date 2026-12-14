# Weekly data refresh

Scripts that re-fetch the datasets behind Who's Answerable that change week to week, rebuild the
same shards in the same shape, and keep the Sources page "How current is each dataset" card truthful.
Python 3 standard library only (no packages; see requirements.txt). Built for a weekly GitHub
Actions run (ubuntu-latest, Python 3.12) inside the public repo, where shards live in `data/`.

## Run

```
DATA_DIR=<repo>/data DATA_GOV_IN_KEY=<key> python3 refresh/run.py            # everything
DATA_DIR=<repo>/data python3 refresh/run.py --only mplads,vonter_bills      # a subset
```

- `DATA_DIR` defaults to the `data` folder next to `refresh/`.
- `DATA_GOV_IN_KEY`: a data.gov.in OGD API key (store it as an Actions secret). Without it the
  three data.gov.in refreshers (PMGSY, JJM, MGNREGA watch) are recorded as `skipped`; nothing breaks.
- `GITHUB_TOKEN` (optional, Actions provides it): used only to lift the GitHub API rate limit for the watch checks.
- Output: `refresh/last_run.json`, per dataset `{status: updated|unchanged|failed|skipped, source, old_as_of, new_as_of, counts, error, seconds}`.

## How a run works

1. Refreshers are grouped by host. Groups run in parallel; inside a group they run one after
   another, so each host only ever sees one request at a time, at least 1.2 s apart, with a clear
   User-Agent, timeouts and retries with exponential backoff. A 401/403, a captcha page or a TLS
   error stops that refresher (no bypassing). Each refresher runs in its own process with a hard
   time cap; if a government site refuses or stalls for a US runner it is recorded as
   `failed: unreachable from runner` / `time cap reached` and the run continues.
2. Each refresher writes its new shards to a staging folder. `run.py` then validates every staged
   file before it replaces the live one: JSON parses; no NaN or Infinity; same top-level type and
   keys as the old file (new files only allowed in `in/mp/`, and must match a sibling's shape);
   record count not below the dataset threshold; no em or en dashes; no personal email address
   (Gmail, Yahoo and similar) or Indian mobile-number pattern in any string. Any failure leaves the
   old shard untouched.
3. `in/freshness.json` (read by the Sources page card) is updated for every dataset that ran
   successfully: "Using", "Newest" and the refreshed flag. Entries are matched by source URL; a
   failed refresher leaves its entry as it was.
4. Shards are written compact (`separators=(",", ":")`, `ensure_ascii` as in the old file,
   `allow_nan=False`), keeping the old key order where keys are unchanged. Re-running the MPLADS,
   PMGSY and JJM builders on the original raw downloads reproduces the published shards byte for byte.

## Files

| File | What it does |
|---|---|
| run.py | Runner, validation, promotion, freshness update, last_run.json |
| common.py | Polite HTTP client, time cap, shard I/O |
| lgd.py | State + district name to LGD district code (port of the original matcher) |
| r_mplads.py | MPLADS eSAKSHI, all sitting MPs |
| r_pmgsy.py | PMGSY progress by district (data.gov.in) |
| r_jjm.py | Jal Jeevan Mission tap connections by district (data.gov.in) |
| r_watch.py | Watch-only checks (MGNREGA, Vonter and urbanmorph GitHub datasets) |
| lookups/ls_seats.json | 543 Lok Sabha seats (pc_id, pc, state, MP name, status) from ECI, for eSAKSHI constituency matching |
| lookups/lgd_districts.json | LGD district list (bharatlas mgnrega_districts layer) |
| lookups/lgd_alias.json | Hand alias tables for renamed or misspelt districts |
| manifest.json | Exactly which shard files each refresher may rewrite |

The lookups contain no phone numbers, emails or MyNeta/ADR data.

## Datasets: what is refreshed and what is not

Test run: 14 Dec 2026, from a Mac in India, against `app/data` (backup first at `backup_data_2026-12-14/`). Total runtime 1,359 s (22.7 min). The JJM group set the length; MPLADS ran in parallel and took 15.3 min.

| Dataset | Shard(s) rewritten | Source | Refreshable | Script | Test run |
|---|---|---|---|---|---|
| MPLADS eSAKSHI MP funds, works, vendor payments | in/mp/*.json (767 MPs), in/mp/index.json, in/india.json (mpl, vend) | https://mplads.mospi.gov.in/digigov/dashboard.html (JSON POST getTilesReportData) | yes | r_mplads.py | updated; 2026-12-12 to 2026-12-14; 768 MPs to 768; 514 MP pages changed; 125,222 to 125,296 vendor payments; 0 unmatched LS rows |
| PMGSY progress by district | in/delivery.json (pm, meta.pmgsy) | https://api.data.gov.in/resource/d4361151-6d41-43c7-98cd-9a6cd90b5ca4 | yes (needs DATA_GOV_IN_KEY) | r_pmgsy.py | updated; 2026-12-12 to 2026-12-14; 714 districts to 714; 2,569 source rows |
| Jal Jeevan Mission tap connections by district | in/delivery.json (jj, meta.jjm) | https://api.data.gov.in/resource/a7d77b40-59c7-4157-b29b-e114f7ec6c01 | yes (needs DATA_GOV_IN_KEY) | r_jjm.py | unchanged figures, as-of 2026-12-11 to 2026-12-13; 714 districts; 1,694,752 habitations; about 170 requests |
| MGNREGA district at a glance | none (shards hold FY 2025-26 full year, which is final) | https://api.data.gov.in/resource/ee03643a-ee4c-48c2-ac30-9f2ff26ab722 | watch only | r_watch.py | unchanged; newest feed is still FY 2026-27, April only; freshness "Newest" updated |
| Vonter blr-municipal-accounts, blr-tenders-bids, bbmp-citizen-grievances, karnataka-projects-works | none (ka/*.json Bengaluru works, bills, tenders) | github.com/Vonter/... | watch only (manual rebuild) | r_watch.py | unchanged; upstream HEAD equals the commit in use for all four |
| Vonter city-officials | none | https://github.com/Vonter/city-officials | watch only | r_watch.py | unchanged; flagged "upstream newer" only because the freshness entry records a download date, not a commit (the download was after the last commit) |
| urbanmorph/city Bengaluru budgets | none | https://github.com/urbanmorph/city | watch only | r_watch.py | unchanged (commit 1b18de3896, 2026-05-17) |
| Smart Cities Mission totals (in/scm.json, town scm) | none | Parliament answers, SPV reports, CAG | manual | none | as_of 2026-03-01; comes from Lok/Rajya Sabha answers and PDFs read by hand |
| PMGSY packages and contractors (in/pmgsy/*.json) | none | pmgsy.dord.gov.in OMMAS reports | manual | none | ASP.NET ReportViewer drill-through per state; fragile, contractors from a 2021 extract, packages change slowly |
| SBM-U (town sbm, gfc) | none | sbmurban.org certification results | manual | none | yearly certification cycle (2024-25 results) |
| PMAY-U (town pmay) | none | pmay-urban.gov.in city-wise progress PDF | manual | none | irregular PDF release (last 09 Sep 2025) |
| AMRUT (town amrut) | none | amrut.mohua.gov.in project pages | manual | none | thousands of pages per crawl, too heavy for a polite weekly run; status changes slowly |
| SBM-G toilets (delivery sb) | none | data.gov.in | manual | none | feed re-stamped daily but frozen at 8 Oct 2024 |
| Finance Commission releases (india fcrel, fiscal/*) | none | MoPR / Finance answers, eGramSwaraj | manual | none | read from Parliament answers and reports |
| District Collectors (in/dcs.json) | none | about 780 district websites | manual | none | multi-site scrape, many sites block scripts or US IPs; postings need a human check |
| Chief Ministers and ministers | none | state and assembly sites, news | manual | none | read by hand, some marked Reported |
| Karnataka tender winners (ka/KPPP.json) | none | kppp.karnataka.gov.in | manual | none | one request per tender (thousands); portal likely refuses non-Indian IPs |
| Link check (LINKS map) | none | all cited URLs | blocked | none | LINKS is hardcoded in index.html line 1104, not a data file; also a US runner would wrongly mark many Indian sites as down |
| CAG reports, budgets, affidavits, ward maps, LGD/bharatlas layers, CityFinance | none | various | manual | none | yearly or need manual reading |

## Hardcoded dates in app/index.html (not edited; these go stale after a refresh)

- line 1145: freshness card subtitle "Checked against the newest official release on 12 Dec 2026"
- line 1151: Sources page sub "Every figure on this site traces to one of these sources. Checked 11 Dec 2026."
- lines 1979 to 2009: SRCREG array (date is the 5th element of each row), e.g. line 1991 MPLADS "12 Dec 2026", line 2003 Delivery "11 to 12 Dec 2026; SBM-G Oct 2024"
- line 332: mplads source note "captured 12 Dec 2026"
- line 1770 and line 1778: MP page notes "MPLADS eSAKSHI ... 12 Dec 2026"
- line 631 and line 733: a hardcoded Karnataka MPLADS table (42 rows, "12 Dec 2026") inside index.html, which the refresh cannot update
- line 1106: CORE_SRC MPLADS row "MP funds for all 42 Karnataka MPs"

Suggestion for index.html: render these dates from in/freshness.json (or refresh/last_run.json copied into data/), and the MP page note from the shard's own "source" field, which the refresher keeps current.

## Notes for the GitHub Actions run

- Locally MPLADS took 15 min and JJM 22 min. Caps: MPLADS 40 min, JJM 30 min, PMGSY 8 min, MGNREGA 4 min, GitHub checks 2 min each. Hosts run in parallel, so the worst case is about 43 min.
- mplads.mospi.gov.in and api.data.gov.in were reachable from India; from a US runner they may refuse or stall. That shows up as `failed` with the old shards untouched.
- Stale MP files are not deleted: if an MP leaves, their in/mp/<id>.json stays (dated in its "source" field) but drops out of in/mp/index.json.
- in/india.json is rewritten whole, but only the mpl and vend fields change. A local build should take those two fields from the refreshed file.

