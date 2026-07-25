# Replication Package — Structure and Assembly

Paper: *Motive Without Mobilization? Earthquakes and Communal Conflict in
Indonesia* (Billy Tulungen, Universitas Indonesia).

This folder is the self-contained deposit. It holds all **code** and all
**documentation**; raw data are obtained per `DATA_AVAILABILITY.md` (confidential
BPS/PODES and licensed ACLED/IPUMS are not redistributed).

## 1. Contents

```text
replication_package/
├── README.md              Deposit README (overview, requirements, instructions)
├── DATA_AVAILABILITY.md   Source-by-source provenance, license, access
├── ASSEMBLY.md            This file (structure + assembly checklist)
├── LICENSE.txt            Code license (BSD-3-Clause); data not re-licensed
├── codebook.md            Variable codebook for the analysis panel
├── code-check.csv         42 exhibits -> program -> log mapping
├── REPLICATION.md         Detailed replication guide (canonical panel, numbers)
├── code/                  ALL code (81 .do + 27 .py + 1 .R), portable
    ├── config.do          <- EDIT $root/$GIS_PYTHON/$GISENV here (only file to edit)
    ├── setup.do           <- install + verify pinned Stata packages
    ├── 00_master.do       <- run this (launch-dir robust: code/ or project root)
    ├── clean_raw/         PODES cleaning (Tier A)
    ├── gis/               MMI/KRB/event spatial joins + Conley/permutation (Python)
    ├── 12_reanchor2005/   id_parent_2005 canonical panel + core checks
    ├── auxiliary/         crosswalk / MMI merge helpers
    └── *.do               analysis, robustness, mechanisms, figures (Tier B)
└── paper/                 Compilable manuscript (added 2026-07-25)
    ├── main.tex           paper source (graphicspath -> figures/)
    ├── main.pdf           compiled manuscript (124 pp)
    ├── main.bbl           pre-built bibliography (aer style); references.bib included
    ├── tables/            the 25 hand-polished exhibit tables main.tex \inputs
    └── figures/           the 8 figures main.tex includes
```

## 2. Portability (done)

Every do-file was made machine-independent: the hard-coded
`cd "/Users/.../2. paper 1"` was replaced by `cd "$root"`, and `$root` is set once
in `code/config.do`. Verified 2026-07-16 by running a child do-file through Stata
with only `$root` set: it resolved paths, read the data, ran the regressions, and
wrote its table with no errors (`clear all` does not clear globals, so `$root`
survives into each child).

The Tier-A GIS scripts (`code/gis/*.py`, `code/*.R`) are portable too: each reads
its project and raster paths from environment variables (`PROJECT_ROOT`,
`SHAKEMAP_ROOT`, `KRB_ROOT`) with an editable fallback default at the top of the
script. Set those variables (or edit the fallbacks) before running Tier A; see
`code/config.do`. All six Python scripts pass a syntax check after this change.

## 3. How to run

1. Obtain/download the data sources listed in `DATA_AVAILABILITY.md` into the
   directory layout shown there (`00. rawdata/`, and, once built, `4. cleandata/`).
2. Edit `code/config.do`: set `$root` (and `$GIS_PYTHON`, `$GISENV` for Tier A).
3. In Stata, change directory into `code/`.
4. Run `do 00_master.do`. Tier A (cleaning) is off by default (`run_tierA = 0`);
   set it to 1 only if you have the confidential BPS microdata and the GIS env.
5. Tables land in `5. output/tables/`, figures in `5. output/figures/`; map them
   to the paper with `code-check.csv`.

## 4. What is and is not included

- **Included:** all code (portable), full documentation, codebook, exhibit map.
- **Not included (rebuilt from source):** confidential PODES microdata, BPS village
  boundaries and identifiers, licensed ACLED/IPUMS extracts, and every derived
  analysis panel that carries a BPS `village_code`. See `DATA_AVAILABILITY.md`.

## 5. Remaining author tasks before openICPSR submission

1. Run `PII_stata_scan.do` on the exact files to be deposited; confirm clean.
2. Fill data access dates and the openICPSR DOI in `README.md` /
   `DATA_AVAILABILITY.md`.
3. Set the deposit title ("Data and Code for: Motive Without Mobilization? …"),
   JEL codes, and the manuscript number.

(Software/package versions are already recorded in `README.md`, verified
2026-07-16. GIS Python/R portability via environment variables is done.)
