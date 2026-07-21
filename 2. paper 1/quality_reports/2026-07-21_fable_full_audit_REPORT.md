# Fable Full-Pipeline Audit — Synthesis Report
Date: 2026-07-21
Auditor: Fable (lead), 7 parallel read-only specialist auditors, plus direct Stata MCP / GIS
re-execution by Fable. Plan: `2026-07-21_fable_full_audit_PLAN.md`.

---

## 1. Executive Verdict

**The pipeline from raw data to the headline and robustness tables is, with one important
exception (§6, Critical #2), reproducible and honest.** Every load-bearing number that appears
in `6. paper/main.tex` and that I independently re-ran or cross-checked against a fresh
(2026-07-20/21) Stata log reproduced to the decimal: the headline TWFE (−0.0203, SE 0.0034,
N=222,335), Callaway–Sant'Anna overall ATT (−0.0108, SE 0.0055, N=217,506), Sun–Abraham,
de Chaisemartin–D'Haultfœuille, the Goodman-Bacon decomposition (96.2%/3.8%), Oster's δ
(−3.87 / −0.37), the spatial-randomization placebo (p=0.002/0.008, B=500), the Roth (2022)
pre-trend power figures, the bad-control table, and the mechanism-heterogeneity interaction.
The previously-documented Block0 data-layer bug (fabricated zeros for pop/n_hh/n_puskesmas in
later PODES waves) is **confirmed fixed** on the current cleandata: I verified directly that
pop/n_hh are honestly missing (not zero) for 2014–2024, and n_puskesmas is honestly missing
only for 2008.

**Identification strategy is sound-with-caveats.** TWFE-under-staggered-timing contamination is
correctly addressed by triangulating CS(2021)/Sun–Abraham/dCdH/Bacon and reporting disagreements
openly rather than picking the best number. The single biggest scientific vulnerability, honestly
disclosed in the paper itself, is that significance is only marginal (p≈0.05–0.10) once inference
is clustered at the true assignment unit (the earthquake event, 26–29 clusters) rather than the
village. This is the paper's real Achilles' heel, not a bug to fix but a limit to keep prominent.

**Two Critical issues need attention before submission:** (1) a SUTVA/donut CS(2021) robustness
number in `main.tex` does not match its current, freshest producer log; (2) the primary analysis
file `podes_mmi_native_b2005.dta` (the input to nearly every table) was rebuilt 2026-07-20 with
no corresponding fresh build log, so its own N is not currently traceable to a log — an
uncomfortable gap at the root of an otherwise well-audited chain. Neither issue appears to change
the paper's qualitative conclusions (all downstream numbers that use this file are internally
consistent and stable), but both should be closed before the "every number traces to a log" claim
can be made without qualification.

Two further Major findings concern **documentation, not data**: the project's own memory notes
misattribute a "94.1% balanced" crosswalk match rate to the current primary pipeline (it belongs
to a retired vintage; the current, verified rate is 87–97% depending on stage), and the paper's
Data Availability statement never discloses which year's BPS village-boundary shapefile was
actually used for the spatial join, even though it materially differs from both label years
(§3).

---

## 2. Provenance Table (raw → clean → analysis, verified N at each step)

| Stage | Source | Verified N | Evidence |
|---|---|---|---|
| Raw earthquake catalog | USGS ComCat, fetch_date 2026-04-09 | 59,976 events, M≥4.0, 2000–2024 | earthquake-exposure-auditor, direct file read |
| ShakeMap raster coverage | USGS ShakeMap products | 1,672 / 1,679 event folders with `mmi_mean.flt` (99.58%) | earthquake-exposure-auditor (file count); note this differs from `PIPELINE.md`'s stale "1,270/1,275" denominator, same % |
| Village boundary geometry (2003 key) | BPS 2011 admin shapefile, dissolved to `ID2003` via `village_crosswalk_1998_2013` | 68,816 features | Fable, `ogrinfo` on `3. temp/peta_desa_2003.gpkg` |
| Village boundary geometry (2005 key, PRIMARY) | BPS **2014** shapefile (`Batas_Desa_Terbaru_2014_BPS.shp`), layered-fill dissolve to `id_parent_2005` | L0 direct 90.5%, cumulative L0-L3 96.1% (residual borrows from 2011- and 2003-vintage polygons) | Fable, code read of `build_peta_2005_from2014.py` / `04b_build_peta_nb2005.do` |
| PODES raw → crosswalk match (nb2005 chain) | BPS PODES 2005–2024 + MFD chain crosswalk | 97.68% raw-to-2005-parent match; 87.15% balanced (native/`id_parent_2003`-keyed panel) | village-crosswalk-auditor, `2. log/12a_collapse_podes_p2005.log` (17 Jul) |
| PODES raw → crosswalk match (as disclosed in main.tex Appendix) | Same chain, reported by wave | 100%/99.9%/98.4%/98.7%/95.9%/98.7%/98.7% by wave; 93.2% balanced retention | main.tex `app:boundary`; **not independently re-run by Fable from raw in this session** — flagged UNVERIFIED-BY-FABLE, cross-checked only against the appendix text |
| Primary analysis panel | `4. cleandata/podes_mmi_native_b2005.dta` | N=432,782 (61,826 villages × 7 waves); `in_sample==1` N=296,079 | Fable, direct Stata `count`/`tabstat`, 2026-07-21 |
| KRB (seismic hazard) sample restriction | PVMBG kawasan rawan gempa, claimed 2010 vintage | in_sample N=296,079 of 432,782 (68.4%) | Fable Stata count; **vintage year UNVERIFIABLE from file metadata** (§3) |
| Windowed first-exposure / g_wave cohorts | `3. temp/firstexp_windowed_p2005.dta` | 3,502 estimable ever-treated villages (cohorts g3–g8) | Fable, fresh `12f_csdid_p2005.do` run, 2026-07-21 |
| Headline TWFE analysis sample | absorbing D_treat spec, controls lagged | N=222,335 (drops always-treated g_wave=2) | `2. log/08_robust_extra_absorbing_nb2005.log` (20 Jul), confirmed by results-table-auditor and by Fable's independent `12e_battery_p2005.do` re-run (N=243,440 without the always-treated drop; same coefficient sign/magnitude) |
| CS(2021) primary estimator sample | notyet-treated control group | N=217,506 | Fable direct re-run, `2. log/12f_csdid_p2005.log`, 2026-07-21 08:43 |

---

## 3. Map / ShakeMap / KRB Vintage — Direct Findings

- **ShakeMap catalog:** fetched 2026-04-09, M≥4.0, 2000–2024, 59,976 events; 99.58% ShakeMap
  raster coverage. Appropriate for the 2005–2024 panel.
- **Village boundary geometry is NOT contemporaneous with either label year.**
  - `peta_desa_2003.gpkg` (legacy b2003 chain): dissolved from the **BPS 2011** admin shapefile
    onto `ID2003` identifiers via the 1998–2013 crosswalk. It is 2011-vintage geometry wearing a
    2003 label.
  - `peta_desa_2005.gpkg` (CURRENT PRIMARY, nb2005/p2005 chain): dissolved from the **BPS 2014**
    shapefile onto `id_parent_2005` identifiers, in four fallback layers (L0 direct dissolve
    90.5% → L1 alt-vintage MFD borrow → L2 borrow from the old 2011-based polygon → L3 borrow
    from the 2003-vintage polygon), each layer province-validated against PODES GPS. Cumulative
    coverage 96.1%. It is predominantly 2014-vintage geometry wearing a 2005 label, with a
    residual ~4–10% borrowing even older or newer vintages.
  - This is a defensible engineering choice (using the most accurate available digitized
    shapefile and dissolving it to the target ID is standard practice when no contemporaneous
    digital boundary exists), but **the paper does not disclose it anywhere.** The Data
    Availability section (main.tex, "Data Availability") states only "village-boundary
    shapefiles are from Statistics Indonesia (BPS)" with no year. Appendix
    `app:boundary` documents the *identifier* crosswalk match rates thoroughly but never
    addresses *polygon geometry* vintage. See Punch-list Major #3.
- **KRB (kawasan rawan gempa) hazard-zone vintage:** main.tex asserts "2010" (PVMBG). This could
  **not be independently verified from the raw files** — the `.gpkg`/`.jpg` files carry no year
  in filenames and unreliable filesystem mtimes (1980 and 2025 both appear, neither meaningful).
  Recommend attaching an explicit PVMBG source citation/document reference. Flagged UNVERIFIED,
  not wrong.
- **PGA→MMI conversion (Wald et al. 1999):** code-verified correct: `MMI = 3.66·log10(PGA_cm/s²)
  − 1.66`, with the previously-documented unit bug (log-raster ln(g) misread as %g) now guarded
  by an explicit `is_log_scale` auto-detection and correction. Confirmed fixed in code.
- **GADMv28 / UNWFP adm2 shapefiles:** present in raw data but folder/file names carry no
  explicit vintage year either; not deeply traced in this pass (used only for auxiliary province
  labeling per prior audits, not for the treatment or sample-restriction variables) — lower
  priority, flagged as unexamined rather than a finding.

---

## 4. Paper-Claimed vs. Fable-Verified Numbers

| Number | Paper-claimed (main.tex) | Fable-verified | Log evidence | Status |
|---|---|---|---|---|
| Headline TWFE, D_treat on conflict_any | −0.0203*** (0.0034), N=222,335 | −0.0202945 (0.0034), N=222,335 | `2. log/08_robust_extra_absorbing_nb2005.log` (20 Jul 15:31); cross-checked by Fable's own `12e_battery_p2005.do` re-run giving −0.0201 (0.0034) on the non-always-treated-dropped sample (N=243,440) | **MATCH** |
| CS(2021) overall ATT, conflict_any | −0.0108** (0.0055), p=0.049, N=217,506 | −0.0108 (0.0055), N=217,506 | Fable direct re-run, `2. log/12f_csdid_p2005.log`, 2026-07-21 08:43; confirmed independently by results-table-auditor against `11_export_staggered_windowed_nb2005.log` | **MATCH** |
| CS(2021) conflict_warga (co-primary) | −0.0028 (0.0045), p=0.54 | −0.0028 (0.0045) | same, both sources | **MATCH** |
| CS drop-cohort-G6 sensitivity | −0.0189 (implied by text) | −0.0189 (0.0072) | Fable direct re-run, same log | **MATCH** |
| Sun–Abraham t0 | −0.0174*** (0.0042) composite; −0.0072** (0.0034) warga | identical | results-table-auditor, `11_export_staggered_windowed_nb2005.log` | **MATCH** |
| dCdH (absorbing) | −0.017*** (0.004); placebo joint p=0.148; N switchers 3,428 | identical | results-table-auditor, `11_export_dcdh_table_nb2005.log` | **MATCH** |
| Goodman-Bacon weights | 96.2% never-vs-timing / 3.8% timing-vs-timing | 0.9619 / 0.0381 | `2. log/08_bacon_absorbing_nb2005.log` (20 Jul), Fable + results-table-auditor | **MATCH** |
| Oster δ | δ ≈ −3.6 to −3.9 (Rmax 1.3R) / ≈ −0.35 to −0.37 (Rmax=1) | −3.867 / −0.373 (conflict_any); −2.092 / −0.189 (conflict_warga) | Fable direct read, `2. log/08_oster_absorbing_nb2005.log` (20 Jul 15:54) | **MATCH** |
| Spatial randomization placebo | one-sided p=0.002; recentered p=0.008–0.010 | k=0/500 → p=0.00200; recentered k=3/500 → p=0.00798 | falsification-placebo-auditor, `2. log/14_spatial_randomization_nb2005.log` (20 Jul) | **MATCH** |
| Roth (2022) pre-trend power | slope50 composite 0.0048/warga 0.0038; displacement +0.0057/+0.0044 | 0.005442/0.004332; +0.004469/+0.003593 (CS); SA slope 0.004813, displacement +0.005683 | falsification-placebo-auditor, `2. log/34_pretrends_power_nb2005.log` (20 Jul 23:29) | **MATCH** (rounds correctly) |
| Joint pre-trend Wald test | "chi2(10)," p=0.007 (composite) / p=0.15 (warga) | chi2(**9**)=22.87, p=0.0065; chi2(**9**)=13.38, p=0.1463 | falsification-placebo-auditor, `2. log/26_pretrend_joint_nb2005.log` (18 Jul) | **MISMATCH (Minor)** — df label wrong; p-values round correctly |
| SUTVA donut, CS(2021) | ATT=−0.0123, p=0.17; Pre_avg=−0.014, p=0.06 | ATT=**−0.0108**, p=**0.232**; Pre_avg=**−0.0205**, p=**0.054** | falsification-placebo-auditor, `2. log/08_sutva_estimate_nb2005.log` (20 Jul, freshest available, sole producer) | **MISMATCH (Critical, see §6)** |
| Event-level (earthquake-cluster) inference | disclosed as marginal, p≈0.05–0.10, 26–29 clusters | confirmed present in text and consistent with `20_event_bootstrap_nb2005` / `13_stacked_event_nb2005` design | econometrics-reviewer read of main.tex L1268-1385 | **MATCH (disclosed honestly)** |
| Master do-file header docstring headline | "−0.0194*** (SE 0.0033), N=225,325" | Not reproduced by any current log or table; actual verified value is −0.0203/N=222,335 | `1. dofiles/00_master_paper1_nb2005.do` L29-31 (comment only, not a paper claim) | **MISMATCH (Minor, code-comment only)** |
| Crosswalk "94.1% balanced" | cited in project MEMORY.md as the current pipeline's match rate | belongs to the retired **b2003, 8-wave** vintage per session log `2026-07-03_fix-crosswalk-seam.md`; current nb2005/p2005 verified rates are 87.2% (balanced, native keying) / 93.2% (balanced, per main.tex Appendix) | village-crosswalk-auditor | **MISATTRIBUTED (Major, documentation only — not a paper error, a memory-file error)** |

---

## 5. Identification & Literature Verdict

**Overall: sound-with-caveats**, consistent with the independent `econometrics-reviewer` finding.

- TWFE-under-staggered-timing contamination is correctly diagnosed and addressed: CS(2021) is
  the stated primary estimator (TWFE demoted to benchmark), triangulated against Sun–Abraham and
  dCdH, with Goodman-Bacon quantifying the forbidden-comparison weight (96.2% clean).
  Disagreements between estimators are discussed in the text rather than concealed.
- Bad-control risk is explicitly interrogated (`tab:badcontrol`), and CS's doubly-robust
  estimator uses covariates as base-period balancing variables, the correct fix for the classic
  TWFE bad-control problem in a distributed-lag design.
- Clustering at village level is defensible but coarser-than-treatment; the paper's strongest
  response is full disclosure of earthquake-event-level bootstrap inference, which drops
  significance to marginal (p≈0.05–0.10). This is the paper's central, honestly-disclosed
  weakness, not a hidden flaw.
- Lag/timing logic is correct; the windowed (May-to-May) exposure fix resolves a documented
  earlier calendar-year lag artifact.
- Literature attribution is accurate for the core econometrics citations (Callaway & Sant'Anna
  2021, Sun & Abraham 2021, de Chaisemartin & D'Haultfœuille [correctly the 2024 ReStat paper,
  matching the `did_multiplegt_dyn` estimator actually used], Goodman-Bacon 2021, Oster 2019,
  Conley 1999, Rambachan & Roth HonestDiD).
- **Mechanism-literature citation issues found** (mechanism-literature-verifier): `civelli_et_al2023`
  is cited (main.tex ~L2170) to support a road-passability claim, but that paper is about urban
  sprawl and social capital, not earthquakes or roads — a genuine mis-citation needing
  replacement. `dejuan2020` is cited (~L2056) for a monitoring/cost-of-organizing-violence
  argument that sits in tension with both the project's own CLAUDE.md (which lists it as an
  explicitly untested channel) and with what De Juan et al. (2020) actually find. `aldrich2012`
  is a weak-fit citation for the income-destruction channel. None of these amount to systemic
  overclaiming; the mechanisms section is otherwise unusually well hedged ("consistent with,"
  "not as proof of it," explicit disclaimers), with one stylistic flourish the paper's own style
  guide warns against ("What an earthquake disrupts... is not the motive... but this social
  technology of mass fighting," L1939-1941).
- Multiple-testing correction (Westfall-Young/BH) on the mechanism family is applied and reported
  exactly as claimed, not overclaimed beyond it.

**Top identification threats, ranked:**
1. Event-level (earthquake-cluster) inference is only marginally significant — the binding
   constraint on the strength of the causal claim.
2. The composite outcome (`conflict_any`) fails the joint pre-trend Wald test (p=0.0065,
   correctly chi2(9) not chi2(10)); the paper leans on the definition-stable `conflict_warga`
   series as a co-primary outcome specifically to manage this, which is reasonable but
   load-bearing.
3. HonestDiD breakdown value (M̄≈0.5) holds for Sun-Abraham but not for the primary CS
   estimator — an unresolved gap the authors flag rather than paper over.
4. The SUTVA donut CS(2021) mismatch (§4, §6 Critical #1) needs resolution; if the true
   post-rebuild number is the log's (ATT=−0.0108, p=0.232) rather than the text's
   (ATT=−0.0123, p=0.17), the SUTVA robustness claim is somewhat weaker than currently stated.
5. Boundary-geometry vintage undisclosed (§3) is a transparency gap more than an identification
   threat, since the spatial join is to KRB/MMI raster values rather than to boundary-dependent
   demographics, but a careful referee doing due diligence would ask.

---

## 6. Prioritized Punch-List

### Critical
1. **SUTVA/donut CS(2021) mismatch.** `main.tex` (L1665, L3158-3159) states ATT=−0.0123 (p=0.17),
   Pre_avg=−0.014 (p=0.06). The sole current producer, `1. dofiles/08_sutva_estimate_nb2005.do`
   (log `2. log/08_sutva_estimate_nb2005.log`, run 20 Jul post-rebuild), reports ATT=−0.0108
   (p=0.232), Pre_avg=−0.0205 (p=0.054). Fix: re-run the do-file, confirm which number is
   current, and update main.tex to match (or identify why the log and text diverge — e.g. a
   different donut radius or spec not reflected in the current script).
2. **Primary cleandata file has no traceable fresh build log.** `4. cleandata/podes_mmi_native_b2005.dta`
   was rebuilt 2026-07-20 15:09 with N=432,782, but its documented producer,
   `1. dofiles/auxiliary/04_mmi_merge_native.do`, has no log from that date — the only log for
   that producer is from 2026-07-02 and shows a different N (436,198). A ~488-village
   discrepancy between the file actually in use and the last documented build of its producer is
   unexplained. Fix: re-run `04_mmi_merge_native.do` (and its upstream b2008/b2011 siblings,
   which currently share and overwrite one log filename — see Major #4 below) and confirm the
   attrition is understood and intentional before relying further on this file.

### Major
3. **Village-boundary geometry vintage undisclosed in the paper.** Neither `peta_desa_2003.gpkg`
   (BPS-2011-vintage) nor the primary `peta_desa_2005.gpkg` (BPS-2014-vintage, layered fill) is
   contemporaneous with its label year. `main.tex`'s Data Availability section and Appendix
   `app:boundary` document only the *identifier* crosswalk, not polygon geometry provenance. Fix:
   add one or two sentences to the Data Availability / Appendix stating the actual shapefile
   vintage(s) used and the layered-fill coverage rates (90.5%/96.1%).
4. **`2. log/04_mmi_merge_native.log` is a shared filename across the b2005/b2008/b2011 builds**,
   so each rerun destroys the prior vintage's audit trail — a direct contributing cause of
   Critical #2. Fix: give each vintage's build its own log filename.
5. **Project MEMORY.md misattributes "94.1% balanced" to the current nb2005/p2005 pipeline.**
   It belongs to the retired b2003, 8-wave vintage (session log `2026-07-03_fix-crosswalk-seam.md`).
   Fix: correct memory notes; the current pipeline's verified rates are 87.2% (native/`id_parent_2003`
   keying, balanced) or 93.2% (per main.tex's own Appendix, `id_parent_2005` keying, balanced).
   This is a documentation error, not a paper error — main.tex's own appendix numbers were not
   found to be wrong.
6. **KRB hazard-zone vintage ("2010," PVMBG) is asserted in the paper but unverifiable from raw
   file metadata.** Fix: attach an explicit PVMBG source document/citation substantiating the
   2010 date, or note the limitation.
7. **Mechanism citation issues:** `civelli_et_al2023` misapplied to a road-passability claim
   (paper is about urban sprawl/social capital, not earthquakes); `dejuan2020` citation logic is
   in tension with the project's own "not tested" classification and with what that paper
   actually finds; `aldrich2012` is a weak-fit citation for the income-destruction channel
   (better fit: Dube & Vargas 2013 or Kirchberger 2017, already in the bibliography). Fix: replace
   or re-justify these three citations (main.tex ~L2056, ~L2068, ~L2170).
8. **REPLICATION.md is out of sync with the live master.** The only `REPLICATION.md` lives under
   `replication_package/`, not at the paper root, documents 14 of 23 current tables, and predates
   five recent master-do-file registration fixes. Fix: sync/promote it before submission.

### Minor
9. Joint pre-trend Wald test: `main.tex` labels it "chi2(10)"/"ten pre-treatment coefficients";
   the log clearly shows chi2(9) (one lead cell collinear/omitted for cohort g6). Fix the df
   label; the reported p-values themselves are correct.
10. Master do-file header docstring (`00_master_paper1_nb2005.do` L29-31) cites a stale headline
    (−0.0194***, N=225,325) that no current log or table reproduces. Comment-only; update to
    −0.0203/N=222,335 to stop future auditors from chasing a ghost number.
11. `PIPELINE.md` ShakeMap coverage denominator is stale ("1,270/1,275 events"; actual current
    catalog gives 1,672/1,679, same ~99.6% share). Update the documentation.
12. ShakeMap `.flt` rasters carry no embedded CRS tag; code assumes WGS84 without asserting it.
    Recommend an explicit CRS check/assertion in the spatial-join script.
13. Two older placebo logs (`08_placebo_reporting_nb2005.log`, `08_placebo_lowint_nb2005.log`,
    both 10-12 Jul) predate the 20 Jul cleandata rebuild. Recommend re-running to confirm they
    still hold, though other placebo/robustness numbers were stable across the rebuild.
14. `aldrich2012` bib entry is formatted as `@article` for what is actually a book; cosmetic fix.
15. `6. paper/figures/fig_event_forest_nb2005.pdf` is a stale copy (13 Jul) that differs from the
    current `5. output/figures/` version (20 Jul); LaTeX's `\graphicspath` means the compiled
    paper is unaffected, but delete/refresh to avoid confusing a future contributor.
16. Path portability: 259 hardcoded absolute paths across ~150 do-files outside the master's
    single `root'`/`GIS_PYTHON'` pattern, in tension with `stata-conventions.md`'s stated
    "no absolute paths" rule. Low priority unless the project is relocated.

---

## 7. Explicitly Unverified in This Pass

- Full raw-to-clean re-derivation of Tier A (licensed PODES/Susenas microdata → harmonized
  panel) was **not re-run from raw** this session; `run_tierA=0` by design, and this audit
  instead spot-checked code logic and existing outputs. Reproducibility of Tier A end-to-end was
  not independently tested; it relies on the project's own `DATA_AVAILABILITY.md` self-report.
- The per-wave crosswalk match rates disclosed in `main.tex` Appendix `app:boundary` (100%,
  99.9%, 98.4%, 98.7%, 95.9%, 98.7%, 98.7%, balanced retention 93.2%) were **not independently
  re-derived from raw wave files by Fable** in this session; only cross-checked for internal
  consistency against the separately-verified native/`id_parent_2003` pipeline numbers, which use
  a different key and are not directly comparable cell-for-cell.
- GADMv28 / UNWFP adm2 shapefile vintage was not deeply traced (used only for auxiliary
  province/district labeling in prior audits, not for treatment or sample construction).
- Susenas mechanism variables ("not yet used" per the Data Availability statement) were out of
  scope for this pass since they are not yet part of the empirical claims in the paper.
- Full Tier B master re-run (multi-hour) was not executed end-to-end; instead, the headline
  chain (TWFE, CS, Sun-Abraham/dCdH/Bacon/Oster via existing fresh logs, one pre-trend test, one
  robustness battery) was independently re-run or freshly log-verified, per the plan's
  practicality note.
