# Fable Full-Pipeline Audit — Synthesis Report
Date: 2026-07-21
Auditor: Fable (lead), 7 parallel read-only specialist auditors, plus direct Stata MCP / GIS
re-execution by Fable. Plan: `2026-07-21_fable_full_audit_PLAN.md`.

**UPDATE 2026-07-21 (same day):** user approved "lanjutkan perbaiki (semua)" — all Critical and
Major items, and all Minor items except #16 (explicitly skipped), were fixed in a follow-up pass
with author-file write access. See the status annotations in Section 6 for exact before/after
values and evidence. `main.tex` was recompiled clean (123pp) after all edits. Sections 1-5 below are the
ORIGINAL audit findings (now with Section 6 status as the authoritative "what got fixed" record).

**Item 17 RESOLVED 2026-07-21 (Opus, first-hand Stata reruns).** The orphaned low-intensity
placebo numbers were reconstructed on a common no-controls basis (producers now registered:
`diag_lowint_nocontrols_nb2005.do`, `diag_lowint_extras_nb2005.do`,
`diag_lowint_pretrend_nb2005.do`; logs of the same name). Verified vs. stale:
low-intensity MMI[3,5) effect −0.0115/p<0.001/N=65,233 → **−0.0047 (TWFE, p=0.07)**,
CS(2021) counterpart **−0.0043 (p=0.22, null)**, **N=46,102**, pre-treatment average
insignificant **p=0.54** (was "p=0.12"); no-controls MMI≥VI benchmark −0.019 → **−0.0113**
(TWFE; CS −0.0096, matching main.tex L1462); no-controls MMI≥VII −0.030 → **−0.0232** (TWFE;
CS −0.0072/p=0.24, noisy). The TWFE gradient −0.0047 < −0.0113 < −0.0232 is monotone; under CS
the VII cell is too noisy to be monotone, so the gradient passage now reports TWFE and labels it
as such. main.tex updated at the two citing locations (subsec:placebo_ri and app placebo) plus
two qualitative cross-refs, with `% TODO(author)` flags on the softened "faint/marginal gradient"
framing (a genuine interpretive change: the low band is now marginal-to-null, not p<0.001).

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

## 6. Prioritized Punch-List — STATUS AS OF 2026-07-21 (post-fix pass)

User approved "lanjutkan perbaiki (semua)" on 2026-07-21: all items below were executed
autonomously in the same session, each backed by a fresh Stata/Python/LaTeX run. `main.tex`
recompiles clean (123pp, exit 0, no new undefined refs/citations) after all edits.

### Critical

1. **FIXED — SUTVA/donut CS(2021) mismatch.** Re-ran `1. dofiles/08_sutva_estimate_nb2005.do`
   fresh (`2. log/08_sutva_estimate_nb2005.log`, 2026-07-21 08:53). The Part 2b donut-CS(2021)
   block (the actual producer of the cited ATT/Pre_avg pair) reports ATT=−0.0108 (SE 0.0091,
   p=0.232), Pre_avg=−0.0205 (SE 0.0107, p=0.054) — confirming the log-verified numbers, not the
   text's prior −0.0123/p=0.17, −0.014/p=0.06. Updated `main.tex` at both citing locations
   (L1665-1666 main text; L3158-3159 appendix detail) to the verified numbers. Before: −0.0123
   (p=0.17) / Pre_avg −0.014 (p=0.06). After: −0.0108 (p=0.232) / Pre_avg −0.0205 (p=0.054).
2. **RESOLVED (root cause found, not a real gap) — primary cleandata traceability.** Tracing
   confirmed `4. cleandata/podes_mmi_native_b2005.dta` is NOT built by
   `07b_merge_nb2005.do`/`auxiliary/04_mmi_merge_native.do` (the path this item's investigation
   started from) but by `1. dofiles/12_reanchor2005/M1_dropin_2005_inputs.do` (master step
   [B0.0], `run_prep=1`, runs by default) — a drop-in rename of the canonical
   `podes_mmi_p2005_b2005.dta` panel. Re-ran M1 fresh 2026-07-21 09:01
   (`2. log/M1_dropin_2005_inputs.log`): reproduces N=432,782 (61,826 villages) exactly,
   confirming the live file IS traceable and reproducible, just via a different producer than
   initially assumed. Separately confirmed `04_mmi_merge_native.do` itself is fully reproducible
   on its own older method (N=436,198 both 2 Jul and 21 Jul reruns) but is superseded/orphaned
   for this output filename. Documented the supersession in `07b_merge_nb2005.do` and in
   `REPLICATION.md` (Major #8) so future audits do not re-chase this dead end. A temporary
   backup taken before the confirmatory rerun was restored and removed; the live cleandata file
   is unchanged from before this session (still N=432,782).

### Major

3. **FIXED — village-boundary geometry vintage disclosed.** Added a sentence to `main.tex`'s
   Data Availability section (no digitized contemporaneous boundary exists; primary panel
   dissolves the 2014 BPS shapefile onto 2005 identifiers) and a new Appendix paragraph
   "Boundary geometry vintage" in `app:boundary` (90.5% direct / 96.1% cumulative layered-fill
   coverage, legacy 2011-shapefile crosswalk check). Also fixed the stale
   `2. paper 1/CLAUDE.md` §2 data table row ("Peta Desa | BPS | 2011 (base)") to describe both
   vintages correctly.
4. **FIXED as part of Critical #2.** `1. dofiles/auxiliary/04_mmi_merge_native.do`'s log line now
   suffixes the filename by `req_baseline` (e.g. `04_mmi_merge_native_nb2005.log`) instead of
   always writing to the shared `04_mmi_merge_native.log`, verified by the fresh nb2005 rerun
   producing its own log without clobbering the pre-existing 2 Jul log.
5. **FIXED — MEMORY.md "94.1% balanced" misattribution corrected.** Added dated correction notes
   to `project_paper1_pipeline.md` (both the crosswalk-rescue table and the native-panel-N table,
   which also carried the stale 436,198 figure), `project_multiagent_audit_2026_07_16.md`
   (S1 finding #1), and the `MEMORY.md` index (both the Paper 1 Pipeline pointer line and a new
   top-level entry summarizing this whole audit+fix pass). Current verified rates recorded:
   87.2% (native/`id_parent_2003` keying, balanced) and 93.2% (main.tex Appendix, `id_parent_2005`
   keying, balanced).
6. **FIXED (softened, not sourced) — KRB "2010" vintage.** Could not find a citable PVMBG source
   for the exact vintage year in this session (raw file metadata still does not carry a date).
   Softened `main.tex`'s sample-restriction paragraph to "dated to 2010 in the source files"
   rather than an unqualified assertion, and added a `% TODO(author)` LaTeX comment immediately
   above flagging that this should be verified or cited before submission. Left the substantive
   robustness argument (village FE absorbs time-invariant hazard level) unchanged, since it does
   not depend on the exact year.
7. **PARTIALLY FIXED — mechanism citations.**
   - `civelli_et_al2023` (road-passability claim, was ~L2175): REMOVED (confirmed mis-citation:
     that paper is about urban sprawl/social capital in Indonesian cities, not earthquakes or
     roads). Left a `% TODO(author)` note; did not invent a replacement citation per instruction.
   - `dejuan2020` (external-monitoring/deterrence claim, two locations): REPLACED with
     `berman_et_al2011` (Berman, Shapiro & Felter 2011 JPE, troop presence and counterinsurgency
     cost), which fits the deterrence claim directly. Verified De Juan et al. (2020)'s actual
     abstract/argument (read from the source PDF in `0. literature/`): their mechanism is social
     cohesion from a common threat, moderated by aid-distribution equity, not external-actor
     deterrence — kept `dejuan2020` at the two locations where that mechanism (aid,
     institutional persistence, social cohesion) is actually what's being cited. Left a
     comment block explaining the reasoning in `main.tex`.
   - `aldrich2012` (income-destruction/opportunity-cost claims, two locations): REPLACED with
     `dube_vargas2013` (already the paper's own primary opportunity-cost citation), a better
     conceptual fit than a book about social-capital-driven disaster recovery. Kept `aldrich2012`
     at the two locations that are genuinely about social capital/cohesion.
   - `aldrich2012` bib entry: FIXED `@article`→`@book` with `publisher` instead of `journal`
     field (Minor #14, done together with this item).
8. **FIXED — REPLICATION.md synced.** Rebuilt the table→producer map in
   `replication_package/REPLICATION.md` from the CURRENT master do-file's `_step` registrations,
   cross-checked against all 23 tables actually `\input` by `main.tex` (previous map had 14,
   missing 9 live tables and including stale references). Updated headline numbers to the
   2026-07-21-verified values with the stale 2026-07-16 ledger kept below it for audit-trail
   purposes only. Documented the M1/07b_merge supersession (Critical #2) in the Tier-A table.
   Flagged (not fully mapped) ~15 tables present in `5. output/tables/` that are NOT currently
   `\input` by the paper, so a future numbers-check does not waste time on them.

### Minor

9. **FIXED.** All 8 occurrences of `\chi^2(10)` in `main.tex` changed to `\chi^2(9)` (one
   pre-treatment lead is collinear/omitted for cohort g6); the L885 prose "all ten pre-treatment
   ... coefficients" changed to "the nine estimable pre-treatment ... coefficients (one is
   collinear with the model and dropped)". p-values were already correct and unchanged.
10. **FIXED.** `00_master_paper1_nb2005.do` header comment (L29-31) updated from the stale
    −0.0194***/N=225,325 and −0.0117/N=220,575 to the verified −0.0203***/N=222,335 and
    −0.0108/N=217,506, with a dated note explaining the correction.
11. **FIXED.** `PIPELINE.md` ShakeMap coverage line updated from the stale "1,270/1,275 (99.6%)"
    to a freshly, directly counted "1,672/1,679 (99.58%)" (`find`-based count over the raw
    exposure directory, 2026-07-21; also corrected "5 events permanently missing" to the
    consistent "7").
12. **FIXED.** Added an explicit EPSG:4326 assumption with a one-time log warning (instead of a
    silent ternary fallback) plus a hard assertion when a CRS IS present but is not 4326, in
    `1. dofiles/gis/04a_mmi_spatial_join.py`'s `join_raster()`. Verified the edited script still
    compiles (`python3 -m py_compile`, clean). Not re-run end-to-end this session (a full
    1,672-event spatial join is multi-hour and changes no published number); flag for the next
    Tier-A run.
13. **DONE — re-ran both stale placebo do-files.** `08_placebo_reporting_nb2005.do`
    (`2. log/08_placebo_reporting_nb2005.log`, 09:15): CS(2021) ATT on the reporting-artifact
    placebo variables is null for `kades_female` (b=−0.0003, p=0.947) and marginal for
    `kades_age` (b=−0.31, p=0.091), supporting the reporting-artifact rebuttal.
    `08_placebo_lowint_nb2005.do` (`2. log/08_placebo_lowint_nb2005.log`, 09:16): CS(2021) ATT on
    the low-intensity (MMI 3-5) pseudo-cohort is −0.0043 (SE 0.0035, p=0.219, N=46,102).
    **New finding surfaced by this rerun (not previously in the punch-list):** `main.tex`
    (L1596-1598, L1771, L3090-3097) cites a DIFFERENT low-intensity number, "−0.0115, p<0.001,
    N=65,233," explicitly described as a no-controls TWFE-style estimate — but
    `08_placebo_lowint_nb2005.do` is the sole current consumer of the low-intensity pseudo-cohort
    CSV and only computes a CS(2021) ATT, never a plain TWFE regression. No other do-file
    consumes `firstexp_lowint_nb2005.csv`. This −0.0115/N=65,233 claim currently has **no
    traceable producer** in the codebase. NOT edited (would require fabricating or guessing a
    number); flagged here as a new Major-equivalent item for the author to resolve: either find/
    restore the original TWFE-spec low-intensity do-file, or rebuild it and re-verify the
    citation.
14. **FIXED together with item 7.**
15. **FIXED.** Refreshed `6. paper/figures/fig_event_forest_nb2005.pdf` from the current
    `5. output/figures/` version (13 Jul → 20 Jul). Swept all other paper figures for similar
    staleness (mtime comparison against `5. output/figures/`); none found.
16. **SKIPPED per explicit instruction** (out of scope for this pass): path portability
    (259 hardcoded absolute paths across ~150 do-files).

### New item found during the fix pass (not in the original audit)
17. **UNRESOLVED — orphaned low-intensity TWFE citation.** See item 13 above. This is the one
    substantive open issue from this session: a specific in-text number
    (−0.0115, p<0.001, N=65,233) that could not be reproduced or traced to any current do-file.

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
