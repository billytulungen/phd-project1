# Independent Audit 2c: Open Verification Items + Analysis Layer

**Auditor:** Fable-2c (independent adversarial pass)
**Date:** 2026-07-31
**Scope:** (A) Close the four BELUM TERVERIFIKASI items from `2026-07-31_fable_cleanraw_audit_REPORT.md`; (B) audit the analysis layer (specification, controls, inference, outcome choice).
**Method:** All numbers from tool executions on 2026-07-31. Diagnostics: `1. dofiles/diagnostics/zz_fable2c_diag*.do`, logs `2. log/zz_fable2c_diag*.log`. Read-only on all data and production scripts.

---

## PART A — Open items from the clean-raw audit

### A1. PODES 2003 `v1704a` category 5 — SETTLED. It is "Keamanan Lainnya" (other security, write-in), NOT "pelajar".

- **Source:** `00. rawdata/PODES/PODES 2003/Kuesioner Podes 2003.pdf`, page 19 (parsed with pdfplumber). Question 1704a prints the codes on the form:
  - 1 = Perkelahian antar kelompok warga
  - 2 = Perkelahian warga dengan aparat
  - 3 = Perkelahian pelajar
  - 4 = Perkelahian antar suku
  - 5 = **Keamanan Lainnya** (Tuliskan / write-in)
- **Raw distribution among gate-positive (v1703==1, N=4,872)** (zz_fable2c_diag1.log): 1 = 2,583 (53.0%), 2 = 349 (7.2%), 3 = 122 (2.5%), 4 = 155 (3.2%), **5 = 1,662 (34.1%)**, missing = 1.
- **Verdict:** The earlier audit's inference ("pelajar, from later-wave ordering") is **refuted** — 2003 uses a different category order than 2008+ (pelajar is code 3 in 2003, and only 2.5% of cases). The production code's own comment (`clean_podes_0024.do:7155-7160`) already had the correct labels; no coding bug, since the outcome uses only the gate and subtypes use codes 1 and 4, both correct.
- **Consequence:** 34% of 2003 conflict-positive villages report an *unclassifiable "other security"* type — a broader residual than student brawls. This makes the 2002 wave's gate-based outcome even less comparable to 2008+ than previously described. Severity contained because the 2002 wave is **not** in the primary p2005 panel (waves 2005–2024). Any b2003-anchored or full-1993/2002 analysis must disclose it. Rating: **MINOR** (documentation), upgrade to MAJOR only if the 2002 wave re-enters an estimation sample.

### A2. PODES 2005 `dist_district_cap` 98/99 heap — SETTLED empirically: right-censored genuine large distances (top-code behavior), not ordinary missing codes. Official-BPS-documentation confirmation remains BELUM TERVERIFIKASI.

Evidence (zz_fable2c_diag1.log, all from raw `podes05.dta` r902bk21 unless noted):

1. **Cliff shape.** Frequencies 90…97 run 97–292 per value; 98 = 4,735; 99 = 3,228; 100 = 8; 101–110 = 1–5 each. Values above 99 exist but are extremely rare (largest 315, 421, 535, 580). p90 = p95 = 98. Total at 98/99 = 7,963 of 68,637 (11.60%).
2. **Cross-wave test (decisive).** Via `3. temp/podes_full_preaggregate.dta` collapsed to `id_parent_2003`: parents whose 2005 distance is missing in production (= the heap + ≥998; N=10,885 with a 2008 value) have 2008 distance **median 98, mean 109.0, p25 47, p75 142** — versus overall 2008 median 27 / mean 42.3, and versus median 11 for parents with 2005 distance 1–20. The heap villages are genuinely FAR villages, censored at ~98, not typical villages with an unknown-distance code.
3. **Travel time consistent.** Heap rows: median 250 min (p75 450) vs 180 min for the genuine 90–110 band and 25 min for 1–20 km. Heap villages are farther in time than the 90–110 band — consistent with true distances ≥ 98 km.
4. **Geography.** Heap share by province: Maluku 51.2%, Kaltim 49.5%, Kalteng 43.7%, Papua 40.7%, Sulteng 39.8% — vs Java/Bali ≈ 0–2%. Aligned with true remoteness.
5. **Contamination sliver.** Decimal companion r902bk22 at the heap: 80.1% ".0", but **16.8% ".8" and 2.3% ".9"** (vs 1.2%/0.25% in the 90–110 band) — 1,522 rows whose "98.8/99.8/99.9" pattern is consistent with a keyed "998/999" (don't-know code) split across the two columns. So roughly one-fifth of the heap may be true unknowns.
6. Same heap in r902ck21 (nearest other district capital): 16,522 obs (24.1%) at 98/99.

- **Verdict:** the production rule (`clean_podes_0024.do:7811`, treat 98/99 as missing in 2003/2005 but keep from 2008) is *defensible but mislabeled*: it deletes right-censored true values, not invalid codes. Keeping them as 98 would be equally defensible (and less selectively missing). No BPS pedoman pencacah exists in `00. rawdata/` to confirm official top-coding — that specific documentary claim stays **BELUM TERVERIFIKASI**; the questionnaire (`Kuesioner Podes 2006 Ind.pdf`, q.902) prints an open km field with no code list.
- **Consequence:** `L_dist_district_cap` for wave-2008 rows is missing for ~11.6% of villages, selectively the remotest ones. Under the missing-indicator control handling the estimation sample is unaffected; the residual issue is a control measured on a censored scale in one wave. Rating: **MINOR** (was M2/MAJOR in the earlier report primarily for the complete-case scenario, which no longer applies — see B6).

### A3. PODES 2008 `n_schl_prm` 6,531 missing — SETTLED: dominated by blank-means-zero keying of the PUBLIC column; ~75% recoverable as structural zeros.

Evidence (zz_fable2c_diag1.log, raw `podes08.dta`, N=75,378):

- `mi(r601b_2)` (public SD count) = **6,531** — exactly the harmonized missing count, so the root cause is entirely the raw public column.
- Of these 6,531: 4,918 also blank on the private column; 5,934 blank the whole public block (TK/SD/SMP/SMU); **6,528 of 6,531 DO answer the neighboring health block** (r604d_2) — so these are not lost interviews.
- **Key fact: 4,929 of the 6,531 have the "distance to nearest SD" column filled** (r601b_4, mean 5.8 km). The distance column is only asked when the village has no school. So for these 4,929 villages, blank = "zero public SD", not "unknown". For comparison, 5,709 villages have an explicit 0.
- This is the *same* blank-means-zero keying defect the production code already documents and fixes for the PRIVATE columns (`clean_podes_0024.do:10022-10035`) — but the fix is not applied to the public column.
- Geography: Aceh 1,927 (29.5%) and Papua 1,315 (20.1%) dominate the missing group.
- **Verdict:** root cause identified. A recode `replace n_schl_prm_pub = 0 if mi(r601b_2) & !mi(r601b_4)` would cut 2008 missing from 6,531 to ~1,602.
- **Consequence:** `n_schl_prm` is a control only; L_n_schl_prm missing for wave-2011 rows is absorbed by the missing-indicator machinery. Rating: **MINOR** (data-quality improvement opportunity, not an estimate threat).

### A4. PODES 2024 non-communal subtype columns — SETTLED: they exist, and they fully account for the 31.1%.

Evidence (zz_fable2c_diag1.log, raw `podes2024_desa_03.dta`):

- All seven subtype blocks exist as counts: `r1301b1k2`…`r1301b7k2` (plus k3/k4/k5 casualty columns).
- Gate-positive (r1301a==1): **2,031**. Gate-positive with NO communal subtype (b1/b2/b6 all zero): **632 (31.12%)** — matches the earlier audit exactly.
- Of the 632: **471 have pelajar (b5) counts > 0**, 136 lainnya (b7), 23 vs-security (b3), 14 vs-government (b4); **all 632 have at least one non-communal subtype recorded; zero villages are gate-positive with no subtype at all.**
- **Verdict:** the 2008+ exclusion rule is complete and intentional; the growing gate-positive-but-no-communal share is real compositional change (mostly student brawls by 2024), not lost data. Strengthens the M1 disclosure case: the paper's 2008+-homogeneous definition robustness row is well-defined.

---

## PART B — Analysis layer audit

### B5. Specification vs the project's written standard — code is internally consistent; the WRITTEN standard is stale, and one figure + the paper's table copies are stale against the pipeline.

Audited: `06_analysis_main_windowed_nb2005.do`, `00b_build_analysis_panel_nb2005.do`, `12_reanchor2005/12e_battery_p2005.do`, `12f_csdid_p2005.do`, all live `08_*`/`09_*`/`10_*`/`13`–`35` steps registered in `00_master_paper1_nb2005.do`.

**Compliant (verified across every live file):**
- Estimator: `reghdfe` LPM, `absorb(village_code wave_num|year_podes)`, `vce(cluster village_code)` everywhere; conditional logit as non-linear robustness; CS(2021) run alongside TWFE in every staggered context (`08_analysis_csdid`, `12f`, `08_doseresponse`, `08_loco_loeo`, `08_notyet_only`, `08_crosswalk_robust`).
- **No live regression uses contemporaneous treatment alone.** The only contemporaneous term is `d6_w0`, always PAIRED with `d6_w1` in the explicitly labeled column 6 of the main table (`06_...:72`) and 12e (`:80`). Treatments elsewhere: `mmi_w1`/`d6_w1` (window t−1), `D_treat` (absorbing, from lagged first exposure), `L1_D_mmi6`, ACLED window dummies.
- Continuous and dummy side by side (main table cols 1–2); MMI≥V/VI/VII thresholds; stars `* 0.1 ** 0.05 *** 0.01`.

**Deviations / defects:**

1. **[MAJOR — staleness, affects the compiled paper] `6. paper/tables/` is 25-for-26 stale against the regenerated `5. output/tables/`.** Every live table in the paper directory predates the Jul-30/31 master rerun (dates Jul 14–27 vs Jul 30–31). Mostly the drift is small (main table d6_w1: paper −0.0090 (0.0031) vs fresh −0.0084 (0.0029)), but `tab_estimator_comparison.tex` is structurally stale: paper copy (Jul 22) says TWFE absorbing w/ controls **−0.0203 (0.0034)**, the fresh Jul-30 output says **−0.0125 (0.0026), N=264,915** — the difference is the 2026-07-28 bad-control fix itself. The paper as compiled today mixes pre- and post-fix numbers.
2. **[MAJOR] `10_eventstudy_estcomp_figs_nb2005.do:85-95` hard-codes the eight estimator-comparison estimates into the forest figure** (comment says "updated 2026-07-21"). The figure was regenerated Jul 30 23:27 with those stale values (−0.0203, CS −0.0108 SE 0.0055, BJS −0.0152, SA −0.0174 ...) while `11_export_estimator_comparison` (Jul 30 22:00) produced different numbers from live runs (−0.0125, CS SE 0.0037, BJS −0.0087, SA −0.0160). `main.tex` pulls the figure straight from `5. output/figures/` (graphicspath, L2557) — so figure and (fresh) table contradict each other. This is the third recurrence of the hardcode-goes-stale pattern the master's own comments document.
3. **[MINOR — documentation] The written standard itself is out of date.** `.claude/rules/stata-conventions.md` §3 and `paper1-quickref.md` "Canonical Regression Spec" still prescribe `L_mmi_mean` calendar-lag + LAGGED controls + `csdid ... time(year_podes)`. The live pipeline (deliberately, per 2026-07-28 resolution) uses window-aligned `d6_w1`/`D_treat`, BASELINE-2002×wave controls, and `time(wave_num)` (the `time(year_podes)` syntax is the known-broken csdid call). The code is right; the rules would fail an audit done against them literally.
4. **[MINOR — hazard] Four orphan do-files with the retired lagged-control set** (`L_pop` etc., which silently deletes waves whose lag is missing) sit in the live folder unregistered in the master: `06_analysis_main.do`, `08_robustness_placebo.do`, `08_robustness_honestdid.do`, `08_robustness_acled.do` (plus `08_robustness_alt_outcome_nb2005.do`, hard-guarded with `error 601`). Verified: none is called by `00_master_paper1_nb2005.do`. Archive them.

### B6. Controls — the fix is baseline×wave controls, NOT missing indicators; applied consistently; wave-1 deletion is solved; residual cost is a silent 3.3% village deletion.

- The 2026-07-28 fix replaced lagged controls with **PODES-2003 (Aug-2002) baseline values × wave dummies** (`bxw_*_3..8`, built in `00b_build_analysis_panel_nb2005.do:127-139`). There is **no missing-indicator machinery anywhere** — the memory/institutional claim that the fix was "missing indicators" is wrong on the current pipeline.
- Verified consistency sweep: every live reghdfe uses `$ctrl_bxw`/bxw set; every live csdid uses the time-invariant `b0_*` levels (valid for the DR first stage). No live file passes b0 LEVELS to reghdfe (which would be absorbed by village FE).
- **Wave-1 deletion is genuinely fixed:** wave 2005 rows carry bxw=0 (omitted category), not missing. rel==−2 event-study observations: 3,160 total, of which **1,241 sit in wave 2005 and are retained** (they were deleted under the old lag controls).
- **Residual defect [MINOR-to-MAJOR]:** villages with no 2002 baseline (no 2003-anchor ancestor) have missing `b0_*`, so every controlled spec silently drops them: **9,898 of 299,201 rows (3.3%), 1,414 of 42,743 villages — including 551 of 7,631 ever-treated villages (7.2%)** and 225 of 3,160 rel==−2 observations (zz_fable2c_diag2.log S3). These are precisely crosswalk-coverage villages (new/split units), i.e., the deletion is selective in the same direction as the known selective attrition. Controlled N = 289,303 vs 299,201 uncontrolled. No disclosure of this in table notes was found. Recommend a missing-indicator (or b0-imputation) robustness row and a table-note sentence.

### B7. Clustering and inference — village clustering is anti-conservative by the project's own numbers; the disclosed hierarchy is right, but the Conley/SUTVA leg runs on a mis-keyed 16% -truncated subsample with a 42%-larger beta.

Corrected count first: treated support is larger than the tasking assumed — **2,937 treated village-waves (d6_w1==1), 2,783 ever-window-treated villages; absorbing D_treat=1 in 41,444 rows, 7,631 ever-treated villages (3,927 estimable cohorts 3–8)** (zz_fable2c_diag2.log S1). Village-cluster asymptotics (37,845–41,329 clusters) are not few-cluster in the textbook sense; the threat is spatial correlation of treatment (26 earthquakes), not cluster count.

What the pipeline itself shows (all fresh logs, Jul 30–31):
| Inference | b (conflict_any, D_treat) | SE | t / p |
|---|---|---|---|
| cluster(village) [main tables] | −0.0125 | 0.0026 | −4.87 |
| cluster(kabupaten), 350 cl. | −0.0125 | 0.0058 | −2.14 |
| cluster(province), 28 cl. | −0.0125 | 0.0075 | −1.66 (p=0.109) |
| province wild bootstrap (Webb, 9,999) | — | — | p=0.140 |
| event-level block bootstrap (26 events, 9,999) | — | 0.00836 | p=0.034 |
| Conley Bartlett 50/100/150 km (audit rerun, current spec) | −0.0177* | 0.0056/0.0063/0.0061 | −3.15/−2.82/−2.93 |

*The Conley beta differs because of the next finding.

- **Verdict on adequacy:** village-clustered SEs understate uncertainty by a factor ≈2–2.5 (Conley ≈2.2×, kabupaten 2.2×, event-bootstrap vs naive 2.8×). The composite result survives every correction except the most conservative few-cluster province inference (disclosed in main.tex L3355-3363 as the "conservative bound"). `conflict_warga` is fragile: village-cluster t=−1.97; kab/prov/wild all fail. Main tables print village-clustered SEs; the hierarchy is disclosed in the robustness appendix — defensible **provided** the headline prose leans on the composite, not warga, and keeps the event-bootstrap p (0.034) visible.
- **[MAJOR] Conley/SUTVA centroid-vintage mismatch.** `08_conley_fwl_export_nb2005.do:30,50` and `08_sutva_export_nb2005.do:20,40` merge the analysis panel — whose `id_parent_2003` variable is, by the M1 rename, actually the **2005**-anchor ID — against `3. temp/village_centroids_2003.csv` (67,544 rows keyed by TRUE 2003 IDs, vintage Apr 30). Verified by execution: **43,981 of 273,273 rows (16.1%) fail the merge and are silently dropped** (`keep(master match)` + `drop if missing(lat)`), and the D_treat coefficient on the surviving subsample is **−0.0177 (0.00278), 42% larger than the primary −0.0125** (zz_fable2c_diag3.log). The paper does disclose a matched-centroid subsample for Conley — but with stale numbers ("N=190,279, about 84 percent, underlying coefficient −0.0269", main.tex L3350-3354, plus "the standard lagged controls" wording in the clogit passage) that match neither the current sample (223,629) nor the current beta. Fix: rebuild centroids on the 2005 anchor (peta_desa_2005.gpkg exists) or merge through the 2003↔2005 bridge; then refresh the paper passage.
- **[MINOR] The fresh Conley chain is broken in the repo:** `conley_fwl_nb2005.csv`/`conley_params_nb2005.csv` were removed by the Z.2 cleanup, and the master's `_pystep` captured no output for B4.2b in the Jul-30 log, so no post-fix Conley SE exists anywhere in the project's own logs — the only in-repo Conley numbers are the Jul-18-era ones. (This audit's rerun above fills the gap: ratio ≈2.2× carries over.)

### B8. Outcome definition dependence — the headline does NOT depend on the 2005 wave; the absorbing estimate STRENGTHENS on the definition-homogeneous 2008+ sample.

`conflict_any == conflict_intergroup` in all 299,201 in-sample rows (verified), so the 2005-vs-2008+ definition drift carries into the estimation outcome one-for-one. Estimates (zz_fable2c_diag2.log S4–S6; identical build to the production files):

| Spec (cluster village, bxw controls unless noted) | Full 2005–2024 | 2008+ only |
|---|---|---|
| d6_w1, controls | **−0.00840 (0.00292)**, N=289,303 | **−0.00744 (0.00301)**, N=247,974 |
| d6_w1, no controls | −0.00491 (0.00308), N=299,201 | −0.00297 (0.00317), N=256,458 |
| D_treat, controls | **−0.01232 (0.00256)**, N=289,303 | **−0.01819 (0.00315)**, N=247,974 |
| D_treat, controls, drop always-treated | −0.01250 (0.00257), N=264,915 | −0.01847 (0.00316), N=227,070 |
| D_treat, no controls | −0.01120 (0.00251) | −0.01609 (0.00310) |
| warga d6_w1, controls | −0.00520 (0.00247) | −0.00531 (0.00256) |

- **Verdict:** including the broader-definition 2005 baseline wave is, if anything, **conservative** for the absorbing headline (−0.0123 → −0.0182 without it) and nearly neutral for the windowed dummy (−0.0084 → −0.0074) and warga (unchanged). The definition drift is a disclosure issue, not a fragility: the paper can state that restricting to the homogeneous 2008+ definition leaves the effect intact or larger. (Caveat: dropping 2005 also removes cohort-3's pre-period, so the 2008+ D_treat estimate mixes definition homogeneity with less pre-period identification; the windowed d6_w1 row is the cleaner apples-to-apples check, and it holds at t=−2.5.)
- Wave means confirm no level jump at the seam within the KRB sample: conflict_any 2005=2.38%, 2008=2.70%, 2011=2.90%, 2014=3.17%, 2018=3.18%, 2021=1.74%, 2024=1.88%.

---

## Consolidated findings

| # | Severity | Finding | Location | Consequence |
|---|---|---|---|---|
| 1 | MAJOR | Paper's `6. paper/tables/` copies (25/26) predate the Jul-30/31 rerun; estimator-comparison table still shows pre-bad-control-fix −0.0203 vs current −0.0125 | `6. paper/tables/*.tex` vs `5. output/tables/*.tex` | Compiled paper mixes pre- and post-fix numbers |
| 2 | MAJOR | Forest figure hardcodes eight stale estimates; regenerated Jul 30 with Jul-21 numbers; contradicts fresh table | `10_eventstudy_estcomp_figs_nb2005.do:85-95` | fig_estimator_comparison in the paper is wrong |
| 3 | MAJOR | Conley + SUTVA exports merge 2005-anchor IDs against 2003-keyed centroids: 43,981/273,273 rows (16.1%) silently dropped; benchmark beta −0.0177 vs primary −0.0125; paper's Conley passage numbers stale | `08_conley_fwl_export_nb2005.do:30,50`; `08_sutva_export_nb2005.do:20,40`; main.tex L3350-3354 | Conley/SUTVA appendix rows computed on selected subsample with inflated beta |
| 4 | MAJOR (disclosure) | conflict_warga fails every beyond-village clustering correction (village t=−1.97; kab t=−1.27; prov t=−0.95; prov wild bootstrap p=0.40); village clustering understates SEs ~2.2× | `08_robust_extra...log`, `08_balance_boottest...log`, audit Conley rerun | Warga-based claims need explicit fragility language |
| 5 | MINOR-MAJOR | Controlled specs silently drop 1,414 no-baseline villages (3.3% rows; 7.2% of ever-treated villages), selective on crosswalk coverage; no missing-indicator handling exists | `00b_build_analysis_panel_nb2005.do:127-139` | Undisclosed sample difference between controlled and uncontrolled columns |
| 6 | MINOR | Written spec standard (stata-conventions §3, quickref canonical spec) contradicts the deliberate live spec (windowed exposure, baseline×wave controls, time(wave_num)) | `.claude/rules/stata-conventions.md`; `paper1-quickref.md` | Future sessions may "fix" the code back to the stale standard |
| 7 | MINOR | Four orphan do-files with the retired lag-control set in the live folder (unregistered) | `06_analysis_main.do`, `08_robustness_{placebo,honestdid,acled}.do` | Wave-deleting control set one accidental `do` away |
| 8 | MINOR | 2003 v1704a cat-5 is "Keamanan Lainnya", not "pelajar" (34.1% of 2003 gate-positives) — earlier audit inference refuted; production code was already correct | Kuesioner Podes 2003 p.19; `clean_podes_0024.do:7155-7160` | 2002-wave outcome even less comparable; wave not in primary panel |
| 9 | MINOR | 2005 98/99 distance heap = right-censored genuine far distances (2008 same-parent median 98, mean 109), ~19% possible keyed-998 unknowns; production's "missing code" treatment mislabeled but contained by bxw controls | `clean_podes_0024.do:7811`; zz_fable2c_diag1.log | Control measured on censored scale in one wave; selective missingness of remote villages |
| 10 | MINOR | 2008 n_schl_prm 6,531 missing: blank-means-zero keying of the PUBLIC SD column; 4,929 recoverable as structural zeros via the filled distance column (the code already fixes the same defect for private columns) | `clean_podes_0024.do:10011-10035`; raw podes08 r601b_2/r601b_4 | Data-quality improvement; control only |
| 11 | INFO | 2024: all 632 gate-positive-no-communal villages carry non-communal subtype counts (471 pelajar, 136 lainnya, 23 vs-security, 14 vs-government); exclusion rule complete | raw podes2024_desa_03 | Confirms 2008+ coding integrity; strengthens M1 disclosure narrative |
| 12 | INFO | 2008+-only restriction leaves the headline intact or stronger (see B8 table) | zz_fable2c_diag2.log | Cheap, powerful robustness row for the paper |

## What remains BELUM TERVERIFIKASI

- Official BPS documentary confirmation that 98/99 was a prescribed top-code in PODES 2005 (no pedoman pencacah in `00. rawdata/`; questionnaire prints an open km field). The empirical verdict (right-censored genuine distances) stands on the cross-wave and geography tests.
- CS(2021) on the 2008+-only sample (only TWFE was run for item 8, per the compute budget).
- Whether the ~19% ".8/.9" decimal slice of the 2005 heap is keyed "998/999" don't-know codes (inference from the decimal distribution only).

---

*Evidence: `2. log/zz_fable2c_diag1.log` (Part A items 1–4), `zz_fable2c_diag2.log` (counts, controls coverage, B8 estimates), `zz_fable2c_diag3.log` (Conley FWL rerun); `1. dofiles/diagnostics/zz_fable2c_conley.py` output in this report's B7 table. Production files and data untouched; new files carry the `zz_fable2c_` prefix; scratch CSVs written to the session scratchpad only.*
