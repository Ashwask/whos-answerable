# Who's Answerable

**Who is answerable for this street, and did they deliver?**

A public-beta civic transparency site for India. Type your street, village, town or pincode. See the chain of people answerable for public works where you live (contractor, engineer, officer, elected representative) and what the official records say.

**Live site:** https://ashwask.github.io/whos-answerable/

## What is on it

- **All 36 states and UTs** (Jammu and Kashmir and Ladakh shown separately, drawn from the Local Government Directory boundary): MPs, MLAs, Chief Ministers and ministers; District Collectors; Finance Commission grants allotted vs released; state budgets; CAG audit findings on public works; official documents and portals.
- **Every district:** collectors, ZP CEOs, MLAs; rural roads, tap water and toilets delivered; rural road contractors; facilities and hazards.
- **2.27 lakh gram panchayats and 5.82 lakh villages:** the chain from panchayat to Chief Minister; Finance Commission money in the panchayat's books; roads by owning department; water.
- **145 cities, ward by ward:** ward officer, corporator, MLA, MP. Bengaluru goes down to each bill and engineer.
- **5,191 town and city councils:** income and spending by year; Swachh Bharat (Urban), PMAY-U housing and AMRUT water and sewerage progress; 15th Finance Commission grants released to each council where states publish them (905 towns in Tamil Nadu, Chhattisgarh, Uttar Pradesh and Uttarakhand).
- **All 100 Smart Cities:** projects completed and ongoing, and central funds used. Project-by-project lists: 72 cities from the official mission data, and 26 more assembled from Smart City company reports, tenders, budget books, CAG audits and news. For Gandhinagar and Kalyan-Dombivali only the plan is public. Items from a city's Smart City plan are listed separately as plans, not works.
- **Every MP:** how much of their MPLADS fund has actually been paid out, and to which named vendors. MPs in post for less than about a year are shown as **Too early**; MPs whose sanctioned works have no payments matched to them in the government's payment report are shown as **Not matched**. Neither is ranked or counted in state and national percentages.
- **Search** by street, locality, village, panchayat, town, district or pincode, or use your location. Street search asks OpenStreetMap only when you press Enter or tap the map search; "Near me" works out your state on your device.

Every source, how current each dataset is, and the licences are on the site's **Sources** page.

## Weekly refresh

Every Monday at 07:00 IST a GitHub Action (`.github/workflows/weekly-refresh.yml`) re-fetches MP fund spending and vendor payments (MPLADS eSAKSHI) for every MP, applies the Too early and Not matched labels, and updates the home page figures and their dates. It also checks whether the Bengaluru and budget sources have newer releases, and records that on the Sources page.

Rural road progress (PMGSY), tap water connections (Jal Jeevan Mission) and MGNREGA come from data.gov.in, which does not answer GitHub's overseas servers. They are refreshed by hand from India with the same scripts: `DATA_GOV_IN_KEY=<key> python3 refresh/run.py`, then commit. The Sources page always shows their actual date.

Each dataset is checked before it replaces the old one: it must parse, keep its structure, not lose more than 5 to 10% of its records, and contain no phone numbers or personal emails. MP fund data is also refused if total payments or named vendors fall by more than 10%, or more than 5 MPs drop from paid to zero, since payments only add up over a term. Payee names that are really bank account numbers, IFSC codes, PANs or GSTINs are replaced. A dataset that fails keeps last week's data. The site is published only if key pages then load without errors. Scripts are in `refresh/`, checks in `tools/`; the one-time collection scripts are in `pipeline/`.

Data that changes yearly or must be read by hand (audit reports, budgets, affidavits, ward maps, officers' postings) is updated manually.

## Evidence

Every figure carries an evidence label: **Official record**, **Audit finding**, **Self-declared**, or **Reported** (news). Pending criminal cases are allegations, not findings, and never change a verdict or ranking. Junior staff are shown as assigned, with no verdict; engineers and inspectors are not named from complaint logs. Contractor records are shown only when the primary document (audit report, order, contract or bill) has been read; news-only records are held back. Gaps are shown as **Not published**.

A state's chain is marked **Full chain live** only when every link (elected, officials, villages, money, contractors) is complete; the rest are **partly named**.

## Link here by LGD code

Any site that knows a place's code in the Government of India's Local Government Directory (lgdirectory.gov.in) can link straight to the people answerable for it:

| Link | Opens |
|---|---|
| `#/lgd/s/<state code>` | the state page |
| `#/lgd/d/<district code>` | the district page |
| `#/lgd/b/<block code>` | the district page with that block's panchayats opened |
| `#/lgd/g/<gram panchayat code>` | the gram panchayat page |
| `#/lgd/<code>` | any of the above, when the code is used for only one kind of place; otherwise a choice is shown |

Example: https://ashwask.github.io/whos-answerable/#/lgd/d/524 opens Bagalkote district, Karnataka. Codes not in the site's data (states without a panchayat layer, town areas) show a search page instead. The lookup files live in `data/gp/lgd/` and are rebuilt with `tools/build_lgd_index.py`.

## Report an error

Open an issue: https://github.com/Ashwask/whos-answerable/issues/new

Anyone named on the site can send a reply or ask for a correction this way. Replies are published unedited, and every correction is dated in this repository's history.

## Run locally

It is a static site. From this folder:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Licence

Code, design, text, and data compiled from sources that allow it: **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)**, see `LICENSE`.

Data built from share-alike sources (ODbL 1.0, GPL-3.0, CC BY-SA) is **not** under CC BY-NC: it keeps its source's licence and can be reused on those terms, including commercially. `DATA-LICENCES.md` lists every such file and field. Other credits are in `NOTICE.md` and on the Licence card on the site's Sources page.

## Privacy

No accounts, cookies, analytics or tracking; the browser remembers only the light or dark theme. "Near me" does not send your location anywhere. Outside services contacted: Google Fonts (typefaces), OpenStreetMap search (only when you choose it) and mugilu.live (live warnings for the place whose page you open). The site is hosted on GitHub Pages.

Phone numbers, personal email addresses and bank or tax identifiers are never published. Where a firm won a tender, the individual who filed the bid is not named. Candidate affidavit figures are limited to those read from the Election Commission's own affidavits; conviction counts are shown only after a person has checked the affidavit page.
