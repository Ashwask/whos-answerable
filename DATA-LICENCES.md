# Data licences, file by file

Most of this repository is under **CC BY-NC 4.0** (see `LICENSE`): the code, design, text, and data compiled from sources that allow it (government records under GODL-India or published as public records, CC0, CC BY 4.0, ODC-BY, MIT).

Some data files are built from **share-alike** sources. Those files are **not** under CC BY-NC. They keep the licence of their source, and anyone may reuse them on those terms, **including commercially**:

| Files | Licence | Built from |
|---|---|---|
| `data/ka/CITY.json`, `data/ka/TRAIL.json`, `data/ka/WARDWORKS.json`, `data/ka/WARDOFF.json`, `data/ka/BUDGET.json` (tender matches) | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | Vonter datasets: blr-municipal-accounts, blr-tenders-bids, bbmp-citizen-grievances (github.com/Vonter) |
| Bengaluru tables embedded in `index.html`: `W4SVC`, `W4WORKS`, `W4AWARDS`, `W4TOP`, `W4META`, `W4OFFT`, `W4YEAR`, `CITYMETA`, `BLRTOP` | ODbL 1.0 | Same Vonter datasets |
| `data/ka/KASHAPES.json`, `data/ka/ROADS.json` | ODbL 1.0 | © OpenStreetMap contributors |
| `data/in/contracts/AS.json` | ODbL 1.0 | CivicDataLab, Assam public procurement (OCDS) |
| `data/city/mysuru/*` (ward boundaries and names) | ODbL 1.0 | OpenCity / Oorvani Foundation |
| `data/city/chennai/*`: ward boundaries, names and zones | ODbL 1.0 | OpenCity / Oorvani Foundation |
| `data/city/chennai/*`: officers, zone officers and corporators fields | [GPL-3.0](https://www.gnu.org/licenses/gpl-3.0.html) | Vonter/city-officials |
| `data/city/mumbai/*`, `data/city/delhi/*`, `data/city/kolkata/*`, `data/city/pune/*`: officers, zone officers and corporators fields | GPL-3.0 | Vonter/city-officials |
| `data/city/pimpri-chinchwad/*`: officers, zone officers and corporators fields | GPL-3.0 | Vonter/city-officials |
| `data/city/pimpri-chinchwad/*`: ward boundaries and names | [CC BY-SA 2.5 India](https://creativecommons.org/licenses/by-sa/2.5/in/) | DataMeet India |
| `data/city/chandigarh/*`, `data/city/coimbatore/*`, `data/city/faridabad/*`, `data/city/vijayawada/*` (ward boundaries and names) | CC BY-SA 2.5 India | DataMeet India |
| `data/city/bhubaneswar/*` (ward boundaries, names and corporators) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | OpenCity / Oorvani Foundation |

**Files that mix two sources** (Chennai, Pimpri-Chinchwad, and the GPL-3.0 cities' boundary fields) are collections of separate parts, not one merged dataset: each field keeps the licence of the source it came from, as listed above. Fields not listed (ward numbers, links, counts computed from official records) are under CC BY-NC 4.0.

Each of these files also names its source and licence in its own `meta` block where the file has one.

## Attribution required by other sources (no share-alike)

| Data | Licence | Credit |
|---|---|---|
| Rural road contractors | ODC-BY | India Data Portal (ISB) |
| The Schemes Register | CC BY 4.0 | urbanmorph/schemes |
| State budget heads | CC BY 4.0 | PRS Legislative Research |
| Block LGD codes | CC BY 4.0 | yashveeeeeeer/india-geodata, from the Local Government Directory |
| Delhi ward boundaries | CC BY 4.0 | Geospatial Delhi Ltd (GSDL), Govt of NCT of Delhi |
| Vadodara ward boundaries | CC BY 4.0 | DataMeet India |
| Patna and Surat ward boundaries | MIT | datta07/INDIAN-SHAPEFILES (Patna cleaned by Jayesh Keswani) |
| Past ward election results | TCPD terms, citation required | TCPD-CASI Urban Local Body Dataset (TCPD-CASI-ULB), 2008-2022, Trivedi Centre for Political Data, Ashoka University and CASI, University of Pennsylvania. No endorsement by TCPD implied. |
| Panchayat, village, district and other layers | CC0 or GODL-India, per layer | bharatlas.com |
| Live warnings and air quality (fetched in the browser, not stored here) | Per source; non-commercial use | mugilu.live, from CPCB via OAQ, Open-Meteo (CC BY 4.0), ERA5 (Copernicus C3S), NASA FIRMS, NDMA/IMD SACHET |
| Street and place search (live, not stored here) | ODbL 1.0 | © OpenStreetMap contributors, via Nominatim |

Government records (election results and affidavits, audit reports, budgets, tenders, scheme dashboards, official district websites) are public government publications, used under GODL-India where it applies and cited on the site's Sources page.
