# Fable Full-Pipeline Audit — Blueprint
Date: 2026-07-21
Auditor: Fable (lead orchestrator), read-only except this plan/report file and scratch diagnostics

## Scope
Independent, end-to-end verification of Paper 1 ("Motive Without Mobilization: Earthquakes and
Communal Conflict in Indonesia") from raw data through headline/robustness estimates and the
identification strategy + literature use. Does NOT modify author do-files, cleandata, or main.tex.
May write new read-only diagnostic .do files to `3. temp/fable_audit/` if a targeted check has no
existing producer, and run existing do-files/diag files via Stata MCP.

## Orientation established before execution
- Two parallel pipeline vintages exist: `b2003` (2003-anchored panel, CS pre-trend FAILS per
  memory `project_csdid_bug_fix.md`) and `nb2005`/`p2005` (2005-anchored, CURRENT PRIMARY per
  `00_master_paper1_nb2005.do` header). Audit focuses on nb2005/p2005 as the canonical chain,
  but will spot-check b2003 remains internally consistent (not silently broken/orphaned).
- Canonical analysis panel per master do-file header: `4. cleandata/podes_mmi_p2005_b2005.dta`
  (id_parent_2005, built in `12_reanchor2005/`), unit-equivalent to
  `podes_mmi_native_b2005.dta` (verified 2026-07-16 per memory).
- Master do-file header currently states: headline D_treat on conflict_any = −0.0194***
  (SE 0.0033), N=225,325; CS(2021) overall ATT = −0.0117 (SE 0.0055), N=220,575. This is the
  PAPER-CLAIMED anchor to re-derive independently — memory also shows a Block0-fix pass that
  produced −0.0201/−0.0108 on a corrected control set. Both numbers will be traced to their
  literal source logs; discrepancy will be reconciled/flagged, not silently picked.
- 41 do-files carry L_pop (memory: PODES later-wave control bug); Block0 fix memory claims this
  is resolved through 3c/3d but flags PGA block + some orphan tables as still unverified as of
  2026-07-19/20. This audit re-checks pop/n_hh/n_puskesmas honesty directly on CURRENT cleandata.

## Phase-by-phase execution plan

### Phase 1 — Raw inventory & vintage (Fable direct + earthquake-exposure-auditor)
- Grep `use`/`import`/`insheet`/shapefile reads across `1. dofiles/clean_raw/*.do`,
  `1. dofiles/gis/*.py`, `1. dofiles/12_reanchor2005/*.do` to build the used-source list.
  Cross-check against `00. rawdata/` directory listing to flag present-but-unused sources.
- MAP VINTAGE: read `merge_map2011_to_panel2003.do` and `04b_build_peta_nb2005.do` /
  `build_peta_2005_from2014.py` / `build_peta_native.py` to determine actual boundary-year
  provenance for both b2003 and nb2005 chains. Confirm via Stata `describe`/`count` on the
  resulting peta .gpkg/.dta, not by reading comments alone.
- ShakeMap vintage: check `fetch_usgs_catalog.py`/`download_shakemap.py` output CSV `fetch_date`
  column and event count (target: 1,270/1,275 events per PIPELINE.md) directly from the raw CSV.
- KRB vintage: confirm PVMBG 2010 KRB raster/vector date from file metadata / directory naming.
- adm2 shapefile (GADMv28) vintage: check folder/file naming for year.
- Delegate depth-first exposure-vintage tracing to `earthquake-exposure-auditor`.

### Phase 2 — Cleaning verification (Fable direct: targeted diag do-files + village-crosswalk-auditor)
- Re-run/read `zz_audit_block0.do` and the `diag_block0_*.do` family via Stata MCP to
  independently re-tabulate pop/n_hh/n_puskesmas/n_schl_prm by wave on CURRENT
  `podes_mmi_native_b2005.dta` — confirm honesty 2008-2024, not just trust memory.
- Crosswalk match rates: re-run or targeted-read `zz_crosswalk_2005_matchrate.do`,
  `diag_crosswalk_audit.do`, `08_crosswalk_robust_nb2005.do` logs. Reproduce the ~94.1% /
  439-852 figures from raw crosswalk files, not intermediate CSVs, where feasible.
- Delegate broader crosswalk/pemekaran audit coverage to `village-crosswalk-auditor`.

### Phase 3 — Merge & exposure construction (Fable direct)
- Verify MMI spatial-join → village assignment logic in `04a_mmi_spatial_join_native.py` and
  the mean-then-max aggregation in `05c_mmi_join_nb2005.do` by reading code + running a Stata
  `describe`/`tab` diagnostic on `mmi_annual_raster_only.csv` / event-level MMI file.
  Reproduce treated-village counts by wave/cohort via Stata `tab` on the merged panel.
- Verify analysis sample N (~42,299 seismic sample per memory; ~225,325/220,575 panel-obs per
  master header) via actual `count if in_sample==1` on the canonical panel.

### Phase 4 — Analysis verification (Fable direct Stata MCP)
- Run (or targeted-read fresh logs for) the headline chain:
  `12_reanchor2005/12e_battery_p2005.do` (TWFE + warga), `12_reanchor2005/12f_csdid_p2005.do`
  (CS), `08_analysis_sunab_nb2005.do` (Sun-Abraham), `08_dcdh_absorbing_nb2005.do` (dCdH),
  `08_bacon_absorbing_nb2005.do` (Goodman-Bacon), `08_oster_absorbing_nb2005.do` (Oster δ),
  one pre-trend test (`26_pretrend_joint_nb2005.do` or CS event-study leads).
- Extract exact coefficient/SE/N/baseline mean from each log via `read_log`. Compare to the
  paper-claimed anchors (master header + memory) and flag any discrepancy > a few percent.
- Delegate cross-check of tables/figures vs. logs to `results-table-auditor`.

### Phase 5 — Identification & literature (Fable direct read main.tex/lit + delegate)
- Assess estimator appropriateness: LPM main + csdid/TWFE staggered pairing, clustering level,
  lag structure, functional form, bad-control risk, TWFE contamination risk under staggered
  timing (addressed via csdid/SA/dCdH — check this triangulation is actually reported together).
- Verify literature citations exist and are used correctly: Callaway & Sant'Anna (2021),
  Sun & Abraham (2021), de Chaisemartin & D'Haultfœuille (2020), Goodman-Bacon (2021),
  Roth (2022)/Roth et al. (2023), Oster (2019), Conley (1999), Rambachan & Roth HonestDiD,
  Wald et al. (1999) PGA-MMI, Becker (1968), Dube & Vargas (2013). Check `references.bib` +
  in-text \citet usage in `6. paper/main.tex`.
- Delegate: `econometrics-reviewer` (ID strategy/mis-specification), `mechanism-literature-verifier`
  (mechanism citations), `falsification-placebo-auditor` (pre-trend/placebo/SUTVA design quality).

### Phase 6 — Synthesis
Write `2026-07-21_fable_full_audit_REPORT.md`: executive verdict, provenance table, vintage
findings, paper-claimed vs. Fable-verified number table (with log paths as evidence),
identification/literature verdict, prioritized Critical/Major/Minor punch-list.

## Parallel fan-out (launched alongside Fable's direct Stata work)
Read-only specialist agents, one message, run concurrently:
1. `village-crosswalk-auditor` — Phase 1/2 crosswalk & pemekaran
2. `earthquake-exposure-auditor` — Phase 1/3 MMI/ShakeMap/vintage/lag logic
3. `replication-package-auditor` — pipeline reproducibility, path portability, do-file order
4. `econometrics-reviewer` — Phase 5 identification/mis-specification
5. `results-table-auditor` — Phase 4 table/figure vs. log consistency
6. `mechanism-literature-verifier` — Phase 5 mechanism citation correctness
7. `falsification-placebo-auditor` — Phase 4/5 pre-trend/placebo/SUTVA design

Fable retains ownership of: every number reported as "verified" (must come from a `read_log`
call Fable itself made or directly inspected), the provenance table, the vintage answer, and
the final synthesis. Subagent findings are corroborating evidence, not substitutes.

## Risks
- Full master re-run is multi-hour; will run targeted do-files/diag files instead and reconcile
  against most-recent existing logs (many from 2026-07-20/21, already fresh).
- Two co-existing pipeline vintages (b2003 vs nb2005) could cause the audit to compare
  incommensurate numbers if not careful about which .dta/log belongs to which chain — will
  tag every number with its vintage.
- Licensed BPS microdata / GIS raster re-derivation (Tier A) is disabled by default
  (`run_tierA=0`) even in the master; full raw re-join may not be practical — will verify
  Tier A outputs' existence/row-counts and spot check code logic instead of a full raw rebuild,
  and say so explicitly if not re-executed from raw.
