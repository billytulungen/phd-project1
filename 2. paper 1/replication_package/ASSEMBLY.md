# Replication Package — Assembly Guide

This folder collects the **deposit documentation** for the AEA / openICPSR
replication package so it does not mix with working files. The **code** stays in
`../1. dofiles/` and the **data** in `../4. cleandata/` (see below for what is
deposited vs. withheld).

Paper: *Motive Without Mobilization? Earthquakes and Communal Conflict in
Indonesia* (Billy Tulungen, Universitas Indonesia).

---

## 1. What is in this folder

| File | Purpose |
|------|---------|
| `README.md` | Deposit README — Data Availability & Provenance, computational requirements, run instructions, exhibit→program map, data citations |
| `LICENSE.txt` | Code license (BSD-3-Clause); data are not re-licensed |
| `codebook.md` | Variable codebook for the analysis panel (metadata + ranges only, no confidential row values) |
| `code-check.csv` | 42-exhibit map: Table/Figure → producing program → verification log → master section |
| `REPLICATION.md` | Detailed internal replication guide (canonical panel, verified numbers) |
| `ASSEMBLY.md` | This file |

Paths inside `README.md` and `code-check.csv` are written **relative to the project
root** `2. paper 1/` (e.g. `1. dofiles/00_master_paper1_nb2005.do`), not relative
to this subfolder.

## 2. What to ADD before uploading

- **Code:** `../1. dofiles/` — preserve the folder structure. Entry point is the
  master `1. dofiles/00_master_paper1_nb2005.do`. GIS/Python and R scripts live
  under `1. dofiles/gis/` and alongside the do-files.
- **Public / derivable data only**, where licensing permits (e.g. ShakeMap-derived
  MMI aggregates). See README §Data Availability for each source's terms.

## 3. What to EXCLUDE (confidential)

- `../4. cleandata/` analysis panels (`podes_mmi_p2005_b2005.dta`,
  `podes_mmi_native_b2005.dta`, …) — PODES-derived; carry BPS village identifiers.
  **Do not upload.**
- Raw PODES microdata and BPS village-ID / layout files.
- ACLED raw extract (licensed — cite, do not redistribute).
- Anything flagged by `PII_stata_scan.do`.

The canonical analysis panel is `podes_mmi_p2005_b2005.dta` (id_parent_2005 keys);
it is unit-equivalent to `podes_mmi_native_b2005.dta` — anchor difference is
key-label only (verified 2026-07-16).

## 4. Author tasks before submission (cannot be automated)

1. **Code portability (AEA requirement).** Every do-file currently hardcodes
   `cd "/Users/billytulungen/PhD Project/2. paper 1"`. Replace with a single
   configurable root (the master already exposes one) or a relative path so the
   package runs on any machine. This is the main remaining refactor.
2. **Run `PII_stata_scan.do`** on the exact files to be deposited; confirm clean.
3. **Fill placeholders in `README.md`:** data access dates and the openICPSR DOI.
4. **Confirm software versions** actually used (Stata/MP 19 + packages; R HonestDiD;
   Python geopandas/rasterio/scipy/scikit-learn) and record them in README.
5. **Deposit metadata:** title "Data and Code for: Motive Without Mobilization? …",
   JEL codes, and the manuscript number.

## 5. Reproduction summary (for the Data Editor)

Because the PODES panel is confidential, this deposit supports **partial
reproduction**: all code, the master file, the codebook, and the exhibit map are
provided; the raw/clean PODES data are obtainable from BPS under their access terms
(see README §Data Availability). Every headline number is traceable through
`code-check.csv` to a program and a verification log.
