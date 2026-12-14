"""Watch-only checks: datasets whose shards are rebuilt by hand, but whose newest upstream
release is checked weekly so the Sources page "Newest" date stays truthful. They never
write shards; run.py only updates the freshness entry's latest_as_of.
"""
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

GITHUB = {
    # dataset name: (repo, freshness source URL, why the shard rebuild stays manual)
    "vonter_bills": ("Vonter/blr-municipal-accounts", "https://github.com/Vonter/blr-municipal-accounts"),
    "vonter_tenders": ("Vonter/blr-tenders-bids", "https://github.com/Vonter/blr-tenders-bids"),
    "vonter_grievances": ("Vonter/bbmp-citizen-grievances", "https://github.com/Vonter/bbmp-citizen-grievances"),
    "vonter_ka_projects": ("Vonter/karnataka-projects-works", "https://github.com/Vonter/karnataka-projects-works"),
    "vonter_city_officials": ("Vonter/city-officials", "https://github.com/Vonter/city-officials"),
    "urbanmorph_city_budgets": ("urbanmorph/city", "https://github.com/urbanmorph/city"),
}


def github_latest(repo):
    h = {"Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok:
        h["Authorization"] = "Bearer " + tok
    d = C.fetch_json(f"https://api.github.com/repos/{repo}/commits?per_page=1", headers=h, timeout=60)
    if not isinstance(d, list) or not d:
        raise C.Unreachable("no commits returned")
    return d[0]["sha"][:10], d[0]["commit"]["committer"]["date"][:10]


def refresh_github(name, stage):
    repo, src = GITHUB[name]
    sha, date = github_latest(repo)
    return {"old_as_of": None, "new_as_of": date, "changed": False, "watch_only": True,
            "counts": {"latest_commit": sha},
            "fresh": {"latest_as_of": f"commit {sha} ({date})"}}


MGNREGA_RESOURCE = "ee03643a-ee4c-48c2-ac30-9f2ff26ab722"
MONTHS = ["April", "May", "June", "July", "August", "September", "October", "November", "December", "January", "February", "March"]


def refresh_mgnrega(stage):
    key = C.data_gov_key()
    if not key:
        raise C.Skip("DATA_GOV_IN_KEY not set")
    base = "https://api.data.gov.in/resource/" + MGNREGA_RESOURCE + "?"
    d = C.fetch_json(base + urllib.parse.urlencode({"api-key": key, "format": "json", "limit": 1}), timeout=120)
    upd = d.get("updated_date") or ""
    # newest financial year present, and its newest month label
    fy_best, month_best = None, None
    for fy in ("2027-2028", "2026-2027"):
        q = {"api-key": key, "format": "json", "limit": 1000, "filters[fin_year]": fy}
        r = C.fetch_json(base + urllib.parse.urlencode(q), timeout=120)
        recs = r.get("records") or []
        if recs:
            ms = {x.get("month") for x in recs if x.get("month") in MONTHS}
            fy_best = fy
            month_best = max(ms, key=MONTHS.index) if ms else None
            break
    latest = f"FY {fy_best}, month label {month_best or 'unknown'}; data.gov.in resource updated {upd}" if fy_best else f"data.gov.in resource updated {upd}"
    return {"old_as_of": None, "new_as_of": upd[:10], "changed": False, "watch_only": True,
            "counts": {"newest_fin_year": fy_best, "newest_month": month_best},
            "fresh": {"latest_as_of": latest}}
