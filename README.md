# Who's Answerable

**Who is answerable for this street, and did they deliver?**

A public-beta civic transparency site for India. Type your street, village, town or pincode. See the chain of people answerable for public works where you live (contractor, engineer, officer, elected representative) and what the official records say.

**Live site:** https://ashwask.github.io/whos-answerable/

## What is on it

- **Every state and UT:** MPs, MLAs, Chief Ministers and ministers; District Collectors; Finance Commission grants allotted vs released; state budgets; CAG audit findings on public works; official documents and portals.
- **Every district:** collectors, ZP CEOs, MLAs; rural roads, tap water and toilets delivered; rural road contractors; facilities and hazards.
- **2.27 lakh gram panchayats and 5.82 lakh villages:** the chain from panchayat to Chief Minister; Finance Commission money in the panchayat's books; roads by owning department; water.
- **146 cities, ward by ward:** ward officer, corporator, MLA, MP. Bengaluru goes down to each bill and engineer.
- **Every MP:** how much of their MPLADS fund has actually been paid out, and to which named vendors.
- **Search** by street, locality, village, panchayat, town, district or pincode, or use your location.

## Evidence

Every figure carries an evidence label: **Official record**, **Audit finding**, **Self-declared**, or **Reported** (news). Pending criminal cases are allegations, not findings, and never change a verdict or ranking. Junior staff are shown as assigned, with no verdict. Gaps are shown as **Not published**.

## Report an error

Open an issue: https://github.com/Ashwask/whos-answerable/issues/new

## Run locally

It is a static site. From this folder:

```
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Licence

Code, design, text and compiled data: **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)**, see `LICENSE`.

Some third-party datasets keep their own licences (ODbL, GPL-3.0, CC BY, GODL). See `NOTICE.md` and the site's Sources page.
