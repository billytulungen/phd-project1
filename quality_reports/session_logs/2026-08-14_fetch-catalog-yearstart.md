# Session Log: fetch_usgs_catalog.py YEAR_START mismatch
Date: 2026-08-14

## Goal
Make the catalogue fetcher's default year range match the catalogue the paper
actually uses, so running the script as documented reproduces the paper's data.

## The defect
`fetch_usgs_catalog.py` had `YEAR_START = 2000`, but the catalogue on disk spans
1990–2024. `--start` is a CLI argument defaulting to `YEAR_START`, and the 1 Aug
re-fetch was invoked as `--start 1990`; the default was never updated.

Evidence from the fetch logs (not inferred):

| Run | Years | Events |
|---|---|---|
| `fetch_catalog_20260409_163907.log` | 2000–2024 | 59,976 |
| `fetch_catalog_20260801_213841.log` | **1990–2024** | **72,745** |

72,745 matches `usgs_earthquakes_indonesia.csv` exactly.

**Consequence:** anyone running the script as documented rebuilt a catalogue
missing the entire 1990s and silently disagreeing with every downstream result.
That decade is not inert — its 430 ShakeMaps moved events at MMI>=VI from 168 to
203 and ever-exposed villages from 14,116 to 15,693.

## Decisions Log
- [20:10] Confirmed the live join already assumed 1990:
  `04a_mmi_spatial_join_native.py:126` has `WINDOW_MIN, WINDOW_MAX = 1990, 2024`.
  So the fix ALIGNS the fetcher with the live pipeline rather than introducing a
  new assumption. The legacy b2003 path (`04a_mmi_spatial_join.py:208`,
  `range(2000, 2025)`) is internally consistent with the old catalogue; left alone.
- [20:15] Set `YEAR_START = 1990`; rewrote the stale docstring block (which had
  said "Year range: 2000–2024" and "Add YEAR_START = 1999 if you include PODES
  2003 L3") to record why 1990 and what the 1 Aug re-fetch changed.
- [20:18] Did **not** re-run the fetch for real. It would overwrite the live
  catalogue, and ComCat is a living catalogue (USGS relocates events and revises
  magnitudes), so a fresh fetch would not reproduce 72,745 byte-for-byte and
  could shift downstream results. Exact replication relies on the archived CSV,
  as the script's own Reproducibility note already states.

## Verification (from actual execution)
- `--dry-run` header: `Years : 1990–2024`; first query `starttime 1990-01-01`,
  last `2024-12-31`; `DRY RUN complete — no file written.`
- `--help` now reports `--start START  First year to fetch (default: 1990)`.

## Session End
Status: Done.

Open items:
- **This file is gitignored** (`*/00. rawdata/`), so the fix is not under version
  control. Same gap as `download_shakemap.py`, which holds the external-drive
  write guard. A narrow `.gitignore` exception for producer scripts under
  `00. rawdata/` is still pending.
- `PIPELINE.md` still documents catalogue coverage as 2000–2024 in 5 places
  (lines 192, 223, 299, 343, 461). Stale for the live nb2005 path.
- `promoter_report/stage3_variable_mapping.py:368` and
  `write_empirical_report.py:243` also emit "2000–2024" into generated reports.

LEARN tags:
- [LEARN:repro] A CLI default that disagrees with how the script was actually
  invoked is invisible in the output but silently unreproducible. Check the RUN
  LOG for the parameters used, not the constant in the source.
