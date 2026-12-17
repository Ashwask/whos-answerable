# Collection scripts

The scripts used to collect and build the site's data from official and public sources: election results, district and panchayat officials, Finance Commission grants, MPLADS, PMGSY, CAG reports, city wards, town finances, Smart Cities and more.

They are kept here for transparency and reuse. Most were written for a one-time build: they expect raw downloads that are not in this repository (they are large) and their working folder appears as `./work/`, relative to where they were run. The weekly refresh lives in `../refresh/` and runs on GitHub Actions.

Left out on purpose: anything that handled MyNeta/ADR data, contractor phone numbers or personal emails (none of that is published), and one script that turned off security certificate checks.

Licence: CC BY-NC 4.0, as for the rest of this repository.
