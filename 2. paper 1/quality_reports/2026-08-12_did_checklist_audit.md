# Paper 1 vs. DiD Practitioner Checklists — Audit

Date: 2026-08-12
Sources audited against:
- **RSBP** = Roth, Sant'Anna, Bilinski & Poe (2023, *J. Econometrics*) Table 1, "A checklist for DiD practitioners" (`did-review-table1.png`)
- **CS10** = Callaway–Sant'Anna-style 10-step DiD checklist (`checklist.png`)

All statuses below are backed by a file, a log line, or a table cell. Nothing is
inferred from what code "should" produce.

---

## Designs in scope

| # | Design | Where it lives | Role |
|---|--------|----------------|------|
| A | Absorbing TWFE `D_treat` + CS(2021) | `08_analysis_csdid_nb2005.do`, `main.tex` §results | Current headline |
| B | Local/stacked same-earthquake | `16_local_stacked_nb2005.do`, `main.tex` §\ref{subsec:stacked} | In paper |
| C | Within-earthquake stacked (dose + binary DiD) | `diagnostics/zz_within_event_{decomp_v4,did_v5,inference_v6}.do` | Diagnostic; **not in paper** |

Design C is the intended replacement for A (see `project_within_event_design_20260812`).
The audit therefore reports A and C separately wherever the checklist answer differs.

---

## RSBP Table 1

### Q1. Is everyone treated at the same time?

**No — staggered.** Checklist requires a heterogeneity-robust estimator.

**Status: PASS (procedurally).**

| Remedy | Evidence |
|---|---|
| CS(2021) | `08_analysis_csdid_nb2005.do:117` — `csdid ... method(dripw) notyet long2` |
| Sun–Abraham | `08_analysis_sunab_nb2005.do` |
| de Chaisemartin–D'Haultfœuille | `08_dcdh_absorbing_nb2005.do`, `tab_dcdh_nb2005.tex` |
| Goodman-Bacon decomposition | `08_bacon_absorbing_nb2005.do`, `fig_bacon_nb2005.pdf` (in paper, line 2953) |
| Side-by-side comparison | `tab_estimator_comparison.tex` (in paper, line 1097) |

**Caveat that the checklist cannot see.** RSBP asks whether the *estimator* is
heterogeneity-robust, not whether the *design* survives. Design A's headline dies
when waves 2021+2024 drop and cohort effects flip sign by calendar wave. Passing Q1
does not rescue that.

---

### Q2. Are you sure about the validity of the parallel trends assumption?

**The paper answers "no" and takes the four-step branch.** That is the correct branch.

| Sub-item | Status | Evidence |
|---|---|---|
| 2.1 Condition on covariates | **PASS** | `$ctrl_base` = baseline-2002 × wave. Paper states the assumption is *conditional*, not unconditional (`main.tex:1388`) |
| 2.2 Event-study plot | **PASS** | `fig_eventstudy_csdid_nb2005.pdf`, in paper at line 1179 |
| 2.3 Pre-test **power** diagnostics | **PASS — and done well** | `34_pretrends_power_nb2005.do`, log verified `9 Aug 2026 01:35:06` |
| 2.4 Formal sensitivity analysis | **PASS with a vintage flag** | HonestDiD (Rambachan–Roth 2023), `tab:honestdid_nb2005`, §\ref{subsec:honestdid} |

**Verified pre-test power numbers** (`2. log/34_pretrends_power_nb2005.log`):

| Outcome | slope at 50% power | observed t=0 | ratio |
|---|---|---|---|
| `conflict_any` | 0.00724 | −0.01610 | 45% |
| `conflict_warga` | 0.00557 | −0.00616 | **90%** |
| `cs_conflict_any` | 0.00489 | −0.02278 | 21% |
| `cs_conflict_warga` | 0.00383 | −0.00912 | 42% |

A linear pre-trend the test catches only half the time is 90% of the `conflict_warga`
estimate. This is the strongest single item in the whole audit and also the most
damaging: it says the `warga` result is not protected by the pre-test.

**Open items under Q2:**

1. **The pre-trend test rejects, and the paper's own gate battery confirms it does not go away.**
   Joint Wald: `warga` χ²(15)=29.4 (p=0.014), composite p=0.000, `conflict_gate`
   p=0.0006. Definition-stability fixed the *magnitude*, not the *identification*
   (`project_gate_outcome_20260809`). RSBP's step 4 branch therefore terminates in
   CS10 step 10, "look for other methods" — which is exactly Design C.
2. **HonestDiD figures are stale.** `fig_honestdid_sd_nb2005.pdf` is dated **Jul 03**,
   `fig_honestdid_rm_dcdh_nb2005.pdf` is **Jun 29**, both predating the 2026-08-09
   Tier-B re-run that reset every coefficient. The table may be current; the figures
   are not.
3. **No sensitivity analysis exists for Design C at all.** No HonestDiD, no pre-trend
   power, on the design that is meant to become the headline.

---

### Q3. Do you have a large number of treated and untreated clusters sampled from a super-population?

This is where the audit finds live breakage.

| Design | Clusters | Status |
|---|---|---|
| A (village-clustered) | thousands of villages | **PASS** |
| B / C (shock-clustered) | 19 / 22 / 24 / 26 — *the count itself is unresolved, see below* | **FAIL, in repair** |

`zz_within_event_inference_v6.do` sets up both RSBP remedies correctly and its header
makes precisely the RSBP argument ("the super-population is not even imaginable: these
are the 22 earthquakes that actually struck"). Execution is another matter:

**Finding 1 (confirmed, blocking): the wild cluster bootstrap did not run.**
All 14 `boottest` calls failed with `rc=198`. Log text:

```
Doesn't work after reghdfe with more than one set of absorbed fixed effects or
with absorbed interaction terms.
  dose: boottest failed rc=198
```

`boottest` cannot read a `reghdfe` fit that absorbs both `sv` (stack×village) and
`sw` (stack×wave). The project already knows this and already documents the fix twice
(`08_balance_boottest_nb2005.do:206`, `08_robust_extra_absorbing_nb2005.do:161`: use
`areg` + `i.wave_num`). A repaired file, `diagnostics/zz_within_event_wcb_v6b.do`, has
been written using FWL residualization — but **it has never been run**: no
`2. log/zz_within_event_wcb_v6b.log` exists.

Because the `capture noisily` wrapper posts a missing p-value and continues, a reader
of `tab_within_event_inference_v6.csv` would see the row and not the failure. Nothing
was silently wrong in the *numbers*; the remedy simply is not there.

**Finding 2: randomization inference is still running.** StataMP (PID 60890, started
18:06) was at draw 200/300 as of 18:26. No `tab_within_event_inference_v6.csv` exists
yet. Observed statistics are already in the log and match v5 exactly:
`conflict_desa` dose −0.0041008, DiD −0.0135093; `conflict_gate` dose −0.0060367,
DiD −0.0197291.

**Finding 3: four different earthquake counts are in circulation.**

| Count | Where | Verified at |
|---|---|---|
| **26** | `main.tex` — 4 places | lines 1377, 1711 (×2), 1869, 1877 |
| **24** | `tab_local_stacked_nb2005.tex` header comment | "24 events" |
| **22** | Design C stack | `tab_within_event_did_v5.csv`, `n_stack` column |
| **19** | Event-level inference | `2. paper 1/CLAUDE.md` §8, Tier-B re-run 2026-08-09 |

CLAUDE.md already flags this ("Setiap pernyataan 'of 26' di `main.tex` harus dihitung
ulang, bukan diskalakan") and it is still open. Under RSBP Q3 the cluster count is not
cosmetic: it is the denominator of every small-G correction and the df of every
reported p-value in Design C.

---

## CS10 — ten-step checklist

| # | Item | Status | Evidence / gap |
|---|---|---|---|
| 1 | Plot the treatment rollout | **Produced, not published** | `fig_rollout_grid.pdf` (Aug 12 18:00, from `12_reanchor_native/94b_rollout_plots.do`). Not in any `\includegraphics` in `main.tex` |
| 2 | Document units treated per cohort | **PASS** | `main.tex:704` "Cohort composition", cohorts G3–G8; `fig_cohort_sizes.pdf` also exists but is likewise unpublished |
| 3 | Plot outcome evolution across cohorts | **Produced, not published** | `fig_cohortpath_conflict_gate.pdf`, `fig_cohortpath_conflict_communal.pdf` (Aug 12 18:00). Not in `main.tex` |
| 4 | Choose comparison group + PT assumption deliberately | **PASS** | `notyet` controls; conditional PT stated and defended (`main.tex:1388`); assignment is physical (ShakeMap), so "who decides treatment" has a clean answer |
| 5 | Event study **without** covariates | **PARTIAL** | No-controls results exist (Appendix Panel C of `tab:group_att`, `main.tex:710`; no-controls LOCO at 1510) but `08_analysis_csdid_nb2005.do:117` estimates the plotted event study **only** with `$ctrl_base`. There is no unconditional event-study *figure* |
| 6 | Add covariates if unconditional PT implausible | **PASS** | And the paper is explicit that this is required, not optional |
| 7 | **Check overlap when using covariates** | **GAP — nothing found** | No propensity-score, common-support, or overlap diagnostic anywhere for the covariate-adjusted CS estimator. Grep for `pscore\|propensity\|common support` returns no CS-design hit. The only common-support enforcement in the project is exact matching in `22_local_matched_nb2005.do` (Design B, ~99% retention) |
| 8 | Event study **after** adjusting for covariates | **PASS** | `fig_eventstudy_csdid_nb2005.pdf` |
| 9 | Sensitivity for PT violations | **PASS for A, stale figures, absent for C** | see Q2 above |
| 10 | If conditional PT not plausible, look for other methods | **IN PROGRESS** | This is Design C. Correct response; not yet in the paper |

---

## Ranked gap list

**Critical**

1. **Wild cluster bootstrap missing for Designs B/C.** `zz_within_event_wcb_v6b.do` is
   written but unrun. Without it, every Design C p-value rests on a cluster-robust t
   with 21 df, which is the exact configuration RSBP Q3 warns against. *Action: run it,
   read the log, confirm `boottest` returns.*
2. **Earthquake count unresolved (26 / 24 / 22 / 19).** *Action: fix one number from the
   Tier-B log, propagate to the four `main.tex` sites and the stacked-table header.*
3. **Overlap check absent (CS10 #7).** `dripw` is doubly robust and leans on the
   propensity model; with baseline×wave covariates and a `notyet` control pool, thin
   overlap is a live risk and is currently untested. *Action: one diagnostic — estimate
   the first-treatment propensity on `$ctrl_base`, plot treated vs not-yet-treated
   support, report the trimmed share.*

**Major**

4. **No sensitivity analysis for Design C.** If C becomes the headline it needs its own
   HonestDiD and its own pre-trend power, not A's.
5. **HonestDiD figures predate the 2026-08-09 re-run** (Jun 29 / Jul 3).
6. **Rollout, cohort-size, and cohort-path figures exist but are not in the paper**
   (CS10 #1–#3). Cheapest fix in the list: three `\includegraphics` in the appendix.

**Minor**

7. **No unconditional event-study figure** (CS10 #5). The numbers exist in appendix
   panels; the plot the checklist asks for does not.

---

## What the checklists confirm is already strong

- Pre-test **power** analysis (RSBP 2.3) is done to the standard Roth (2022) asks for,
  and it is reported honestly even though it undercuts the `warga` result.
- Estimator coverage (RSBP Q1) is unusually complete: CS, Sun–Abraham, dCdH, Bacon,
  all side by side.
- The paper commits explicitly to *conditional* PT rather than asserting the
  unconditional version (RSBP 2.1 / CS10 #4, #6).
- Design C's inference file asks RSBP Q3 by name and reaches for the design-based
  answer, which is the response the table actually recommends when the
  super-population cannot be imagined. The design is right; only the execution broke.

---

---

# Follow-up, same session: gaps 1 and 3 closed

## Gap 1 — wild cluster bootstrap now runs (RSBP Q3)

`zz_within_event_wcb_v6b.do` executed clean 2026-08-12 18:49:07, all 14 calls, no FWL
mismatch, no `boottest` failure. Table: `5. output/tables/tab_within_event_wcb_v6b.csv`.

| Outcome | Spec | b | cluster-t p | **WCB p** | WCB 95% CI |
|---|---|---|---|---|---|
| `conflict_gate` | dose | −0.0060367 | 0.0756 | **0.0310** | [−0.016917, −0.000696] |
| `conflict_gate` | DiD | −0.0197291 | 0.1299 | **0.0616** | [−0.068254, 0.000585] |
| `conflict_intergroup` | dose | −0.0049274 | 0.1595 | 0.1193 | [−0.016334, 0.000660] |
| `conflict_intergroup` | DiD | −0.0195752 | 0.1220 | **0.0330** | [−0.066946, 0.002742] |
| `conflict_desa` | dose | −0.0041008 | 0.1306 | **0.0616** | [−0.013680, 0.000689] |
| `conflict_desa` | DiD | −0.0135093 | 0.1316 | **0.0559** | [−0.050355, 0.000731] |
| `conflict_ws` | DiD | −0.0084198 | 0.1856 | 0.1670 | [−0.030876, 0.001755] |
| `conflict_warga` | DiD | −0.0080955 | 0.1936 | 0.1873 | [−0.030115, 0.001948] |
| `conflict_noncom` | DiD | −0.0007428 | 0.8249 | 0.8948 | [−0.010598, 0.008887] |
| `conflict_gate_only` | DiD | +0.0001646 | 0.4646 | 0.4900 | [−0.000323, 0.001220] |

The cluster-robust t on 21 df was conservative for the focal outcomes, as the do-file's
header predicted, and the shift is not mechanical: WCB p *rises* for the null outcomes
(`noncom` 0.32 → 0.40, `gate_only` 0.52 → 0.73) while it falls for the focal ones. Only
`conflict_gate` dose has a WCB confidence set excluding zero.

## The RI and WCB p-values disagree, and RI is the suspect

`tab_within_event_inference_v6.csv` (RI completed 18:37:13) reports **p = 0.0033 for all
four focal specifications**, that is 0 of 300 draws at least as extreme, which is the
smallest value 300 draws can produce (1/301). WCB puts the same four at 0.031–0.062.

The do-file's own stated criterion was "if they agree, the reported p-values do not hinge
on which framing a referee prefers". They do not agree; the gap is 10–20 fold.

The likely cause is that the permutation destroys the spatial autocorrelation of shaking.
Real MMI is spatially smooth, so treated villages inside a footprint are contiguous;
permuting intensity across villages within a footprint scatters them, and a scattered
treatment can never align with spatially correlated outcome structure. The permutation
distribution is therefore far too tight and the RI p is anti-conservative.

**Do not quote 0.0033.** The defensible small-G number is the WCB p. A valid design-based
test would need a permutation that preserves spatial structure, for example rotating or
translating the MMI field within each footprint, or permuting contiguous blocks rather
than individual villages.

## Two defects found and fixed in v6b

1. **FWL residualised on mismatched samples.** `conflict_noncom` and `conflict_gate_only`
   have N=300,908 against 301,354 for the rest. The outcome was residualised on its own
   sample while the treatment used the full one, breaking the FWL identity by ~1.3e-6 and
   tripping the guard. Fixed by conditioning both residualisations on
   `esamp & !missing(y)`. Both outcomes now estimate.
   *The guard worked exactly as designed: it refused to bootstrap a model it could not
   verify, rather than reporting a number quietly built on the wrong sample.*
2. **Duplicated output.** The 18:40 MCP invocation fired the do-file twice concurrently,
   producing 20 rows for 10 results. A single batch run produces 14 rows. Cause was the
   harness, not the code.

## Gap 3 — overlap diagnostic built (CS10 #7)

New file `1. dofiles/diagnostics/zz_overlap_pscore_csdid.do`, run 2026-08-12 18:49:43.
Outputs `tab_overlap_pscore_csdid.csv` and `fig_overlap_pscore_csdid.pdf`. It estimates,
cohort by cohort, the propensity of first exposure on the covariates the paper actually
conditions `csdid` on (`$ctrl_base`), against that cohort's own not-yet-treated pool.

**Strict common support: clean.** No treated village in any cohort sits above the entire
control score distribution (1 of 3,207 in the pooled ever-treated comparison).

**Weight concentration: not clean, and highly uneven across cohorts.**

| Cohort | N treated | N control | **ESS as % of nominal** | Heaviest weight | Top 1% weight share |
|---|---|---|---|---|---|
| ever (G3–G8) | 3,207 | 30,288 | 85.9% | 5.1× | 2.6% |
| G3 | 880 | 32,615 | 82.2% | 5.6× | 2.6% |
| G4 | 1,145 | 31,470 | 85.7% | 2.7× | 2.2% |
| **G5** | **37** | 31,433 | **3.5%** | **583×** | **24.9%** |
| G6 | 203 | 31,230 | 52.4% | 6.7× | 4.4% |
| **G7** | **721** | 30,509 | **41.0%** | **74×** | **7.9%** |
| G8 | 221 | 30,288 | 66.5% | 29.5× | 5.5% |

G5's ATT is nominally built on 31,433 controls and effectively on 1,036, with a single
control village carrying 583 times the mean weight and the heaviest 1 percent holding a
quarter of all weight. G7 matters more for the paper: it is the cohort whose ATT the text
highlights as largest (−3.3 points, p=0.09, `main.tex:1020`), and its effective control
sample is 41 percent of nominal with a maximum weight 74 times the mean.

The pooled comparison is healthy (85.9%), so this is a *cohort-level* fragility, not a
design-wide failure. It belongs in the text next to the cohort ATTs, which currently
report N without reporting that two of the six rest on a small fraction of it.

**Do not read the trimming column as alarming.** The [0.1, 0.9] rule drops 93–97 percent
in every cohort, but that is mechanical: the propensity of belonging to one small cohort
is tiny by construction (37 of 31,470), so nearly every score falls below 0.1. The
informative columns are ESS and the strict-support count.

---

---

# Gap 2 closed: the earthquake count

## The four numbers were not four errors

Traced to their producing logs, three of the four are correct and describe different
objects. Only one is wrong, and it propagated.

| Count | What it actually is | Verified at |
|---|---|---|
| **19** | events with ≥20 in-sample **first-treated** villages: the stacked design's cluster count | `13_stacked_event_nb2005.log:154`, `20_event_bootstrap_nb2005.log:26` |
| **24** | stacks in the **local** design (treated vs felt-controls MMI∈[4,6) in the same footprint) | `16_local_stacked_nb2005.log:114` |
| **22** | shocks in the **within-earthquake** design after merging and the waves 3–8 restriction | `tab_within_event_did_v5.csv`, `n_stack` |
| **26** | **nothing.** No log computes it. | — |

`26` survives only as a hardcoded string in four producers, while every computation
beside it used `r(N)`. `20_event_bootstrap_nb2005.do:70` printed "resample 26 events"
directly under its own `local NE = r(N)` echoing 19. `main.tex` inherited the label.

## What that stale label was hiding

Correcting it forced a re-read of every number in the affected passages, and most of
them were stale too, dating from before the 2026-08-09 Tier-B re-run.

| `main.tex` claim | Was | **Verified** | Source |
|---|---|---|---|
| equal-weighted event mean | −0.0065 / −0.007, p=0.58 | **−0.0148, p=0.34** | `stacked_event_specific.dta`, n=19 |
| events negative | 15 of 26 | **12 of 19** | same |
| large-footprint events | seven | **six** | `13_stacked_event_nb2005.log:587` |
| their mean effect | −0.022 | **−0.038** | same |
| significantly negative among them | four | **five of six** | recomputed, t<−1.64 |
| positive among them | three, one significantly (+0.029) | **one, none significantly (+0.004)** | recomputed |
| largest first-treated cohort | 623 villages, Pidie Jaya, positive | **824 villages, negative (−0.011, t=−1.83)** | recomputed |
| smaller events | nineteen, mean −0.001, eleven negative | **thirteen, mean −0.004, seven negative** | recomputed |
| clean-post share | 90% of first-treated villages | **73.7% of events (14 of 19)** | `28_timing_clean_nb2005.log:141` |
| divergence, treated-weighted | +0.060 | **+0.0949** | `25_composition_shocklevel_nb2005.log:366` |
| its bootstrap CI and p | [+0.006, +0.112], p=0.031 | **[+0.0200, +0.1550], p=0.0146** | same |
| leave-one-out range | [+0.045, +0.075] | **[+0.0809, +0.1140]** | `:312` |
| divergence positive in | 14 of 26 | **10 of 19** | `:256` |
| equal-event divergence | +0.043 | **+0.0610** | `:269` |

Direction and significance survive everywhere. Several results are now **stronger**:
the composition divergence roughly doubles and its p halves; five of six large events
are significantly negative rather than four of seven.

**One substantive change, flagged for author review.** The appendix passage conceded
that "three of the seven are positive, one significantly" and that "the single largest
cohort, the Pidie Jaya event, is the positive Aceh cohort we flag and set aside". On
the current data the largest stacked cohort is 824 villages and is *negative* and
marginally significant. That sentence was not a number to swap but a claim that is no
longer true, so the concession has been rewritten to match the data. Rewriting a
concession into a stronger position is an authorial call, not a mechanical fix: please
review `main.tex` around the large-versus-small split.

## A second defect found while fixing the first

`21_forest_fig_nb2005.do` drew its reference lines from **hardcoded** values,
`tvw = -0.0179` with CI `[-0.0364, +0.0004]`, described in a comment as coming from
`20_event_bootstrap`. The bootstrap actually returns **−0.02423, CI [−0.04680, −0.00679]**.
The drawn interval contained zero; the real one does not, so the published figure
understated the very result it cited. Its y-axis was also hardcoded to 26 rows for 19
events. Both fixed: the file now reads the estimate, CI and event count from
`3. temp/tab_evinf_panelA_bootstrap.dta`, errors out if that file is absent, and warns
if the counts disagree. Re-run verified 19:01 —
`reference lines from 20_event_bootstrap: tvw=-0.02423 CI [-0.04680, -0.00679]`, no warning.

The copy in `6. paper/figures/` was dated **21 July**, older than the one in
`5. output/figures/`. Both are now current.

## Files changed

- `6. paper/main.tex` — six passages (lines ~1304, 1321, 1377, 1711, 1869, 1877, 2822)
- `1. dofiles/20_event_bootstrap_nb2005.do` — `di` now uses `` `NE' ``; four stale comments
- `1. dofiles/28_timing_clean_nb2005.do` — row label from `` `n_stack_events' ``; Panel A
  header corrected from "share of first-treated villages" to "share of earthquakes",
  which is what its cells have always contained
- `1. dofiles/21_forest_fig_nb2005.do` — reference lines and axis de-hardcoded
- `5. output/figures/` and `6. paper/figures/` — forest figure regenerated

**Not yet re-run**: `28_timing_clean_nb2005.do` and `20_event_bootstrap_nb2005.do`. Their
label fixes are cosmetic and their numbers are unchanged, but the regenerated
`tab_timing_clean_nb2005.tex` still carries the old "The 26 stacked earthquakes" row
until that file runs again.

---

---

# Gap 4, part one: Design C now has a pre-trend power analysis

`1. dofiles/diagnostics/zz_within_event_pretrends_v7.do` (new), run verified, output
`tab_within_event_pretrends_v7.csv`. Roth (2022) applied to the within-earthquake design,
stack construction inherited unchanged from v5 so the sample matches every other
within-event number.

**The design has exactly one pre-period.** rel=−1 is the reference, rel=−2 is the only
pre-coefficient, so `numpre = 1`: the linear trend is pinned by a single point. That is
the weakest a pre-test can be while still existing.

| Outcome | placebo rel=−2 | p | % of base | slope at 50% power | bias/estimate at rel=0 | at rel=+1 |
|---|---|---|---|---|---|---|
| `conflict_desa` | +0.01137 (0.01415) | 0.43 | 69% | 0.0277 | **2.78** | **4.50** |
| `conflict_gate` | +0.02295 (0.01818) | 0.22 | 58% | 0.0356 | **2.56** | **4.45** |
| `conflict_intergroup` | +0.01916 (0.01774) | 0.29 | 61% | 0.0348 | **2.33** | **5.17** |

**Reading.** A linear pre-trend that this design's own placebo would catch only half the
time is **2.3 to 5.2 times the size of the estimated effect**. The comfortable placebo
p-values (0.22–0.43) therefore carry almost no information: the test cannot see trends
several times larger than the thing being measured. Quoting "the placebo is
insignificant" as evidence for parallel trends in Design C would be exactly the error
Roth (2022) is written against.

**But the direction matters, and it cuts the right way.** All three placebo coefficients
are *positive* while all three effects are *negative*. A pre-trend of the sign actually
observed would bias the post coefficients upward, so the true effect would be *more*
negative, not less. An undetected trend of the estimated sign attenuates the result
rather than manufacturing it.

**Consequence for the paper.** Design C's credibility cannot rest on its pre-test
passing, because its pre-test is close to uninformative. It has to rest on the
within-earthquake logic itself, namely that treated and control villages are struck by
the same shock in the same wave so stack×wave fixed effects absorb the event, plus the
sign argument above. That is a defensible position but it is a *different* argument from
the one the retired design made, and the text should say so plainly.

## Gap 4, part two: HonestDiD for Design C

`1. dofiles/diagnostics/zz_within_event_honestdid_v8.do` (new), run verified, output
`tab_within_event_honestdid_v8.csv`. Relative magnitudes (M̄), which is the only feasible
variant with one pre-period; the smoothness restriction bounds second differences and
needs two. Targets reported both ways: honestdid's default first-post-period, and the
paper's actual estimand, the average over rel = 0, +1, +2.

**Breakdown M̄, the largest multiple of the observed pre-period violation at which the
robust interval still excludes zero:**

| Outcome | first post period | average post effect |
|---|---|---|
| `conflict_desa` | none, not even M̄=0 | **M̄ = 0** |
| `conflict_gate` | none, not even M̄=0 | none, not even M̄=0 |
| `conflict_intergroup` | none, not even M̄=0 | none, not even M̄=0 |

Only `conflict_desa` on the paper's own estimand has an interval excluding zero at all
(M̄=0: [−0.0172, −0.0012]), and it dies immediately: at M̄=0.5 the interval is
[−0.0488, +0.0215]. **The result cannot tolerate a post-treatment violation even half as
large as the violation already visible before treatment.** `conflict_gate` and
`conflict_intergroup` never exclude zero, which is consistent with their cluster-t
p-values of 0.13 and 0.12.

**Read together with v7 this is the binding constraint on Design C.** The pre-test cannot
see trends 2.3–5.2× the effect, and the effect cannot survive a violation 0.5× the
pre-period violation. Those two facts close on each other: the design is asking the data
to rule out something the data has no power to rule out.

**The one thing that is not accounted for is sign.** HonestDiD's relative-magnitudes set
is two-sided, so it allows exactly the violation that would manufacture a negative
result. The observed pre-trend runs the other way (positive placebo, negative effect), so
the violation the data actually hints at attenuates rather than creates the finding.
Rambachan and Roth provide sign-restricted and monotonicity-restricted variants of the
same restriction, and imposing the sign the pre-period actually shows would very likely
move the breakdown M̄ substantially. That is the natural next run and is recommended
below rather than asserted here, because it is an added assumption, not a free lunch.

---

---

# Recommendation 2 executed: a second pre-period

`1. dofiles/diagnostics/zz_within_event_twopre_v9.do` (new), run verified, output
`tab_within_event_twopre_v9.csv`. The event window widens from [−2,+2] to [−3,+2] and the
sample is rebalanced so every event-time cell is drawn from the same shocks.

## What the data allowed, which is not what was planned

A fully balanced [−3,+2] window is **infeasible** on a 7-wave panel and the run proved it
rather than assuming it: rel=−3 needs onset ≥ 6 while rel=+2 needs onset ≤ 6, so only
onset=6 qualifies, which is 5 shocks. Observed cell counts were −3:14, −2:14, −1:14, 0:14,
+1:11, +2:5. **The pre side is perfectly balanced at 14 shocks; the imbalance is entirely
on the post side**, which is the opposite of the original defect and far less damaging,
since the placebo comparison is now like-for-like.

Two balanced windows are therefore carried, and both verified balanced in the log:
`bal14` = 14 shocks, cells −3..0; `bal11` = 11 shocks, cells −3..+1.

## The pre-test went from uninformative to informative

Roth (2022) slope detectable at 50% power, and what it implies relative to the effect:

| Outcome | numpre=1 (v7) | **numpre=2 (v9, bal14)** | bias/effect: was → **now** |
|---|---|---|---|
| `conflict_desa` | 0.0277 | **0.00442** | 2.78 → **0.31** |
| `conflict_gate` | 0.0356 | **0.00566** | 2.56 → **0.25** |
| `conflict_intergroup` | 0.0348 | **0.00503** | 2.33 → **0.26** |

**A roughly sixfold improvement.** The pre-test now detects trends about a quarter to a
third the size of the effect, instead of trends two to five times larger than it. This is
the single most consequential result of the audit: it converts the design's pre-period
from decoration into evidence.

## And the pre-period looks genuinely flat at rel=−3

| Outcome | rel=−3 | rel=−2 | rel=0 | joint placebo p |
|---|---|---|---|---|
| `conflict_desa` | −0.00032 (0.95) | +0.01240 (0.36) | **−0.01424 (0.095)** | 0.263 |
| `conflict_gate` | −0.00101 (0.87) | +0.02161 (0.20) | **−0.02256 (0.041)** | 0.343 |
| `conflict_intergroup` | +0.00217 (0.69) | +0.02076 (0.21) | −0.01938 (0.104) | 0.403 |

The rel=−3 coefficient is essentially zero for all three. The positive bump sits entirely
at rel=−2, is insignificant, and now faces a joint test that does not reject.

## The effects also get stronger on the balanced sample

`conflict_gate` at rel=0 moves from −0.0139 (p=0.127) on the 22-shock unbalanced sample to
**−0.0226 (p=0.041)** on bal14, i.e. significant at 5 percent for the first time in this
design. `conflict_desa` moves from −0.0100 to −0.0142, `conflict_intergroup` from −0.0149
to −0.0194.

## HonestDiD, now with the smoothness restriction available

`conflict_gate`, bal14, relative magnitudes: excludes zero at M̄=0 **and M̄=0.5**, breaking
down between 0.5 and 1.0. In v8 on the unbalanced sample it never excluded zero, not even
at M̄=0. `conflict_desa` on bal14 does *not* exclude zero even at M̄=0, a reversal from v8,
because the bal14 target is a single post period (p=0.095) rather than an average of three.

**A methodological defect was found and fixed mid-run.** The first v9 pass fed
`delta(sd)` the same `mvec(0 0.5 1 1.5 2)` used for `delta(rm)`. For `rm` M̄ is a multiple
of the observed pre-period violation; for `sd` it is an **absolute** bound on the second
difference, in outcome units. On a binary outcome with a base rate near 0.02 that grid
asks whether the result survives a curvature of 50 to 200 percentage points, and the
returned intervals were ±0.5 to ±2, meaningless. The `sd` grid is now scaled to the
outcome (0 to 0.01, about half the base rate).

## What this costs, stated plainly

14 shocks instead of 22, and a later, higher-baseline subsample (`conflict_gate` base
0.0466 against 0.0393). The estimand has shifted toward later, better-measured
earthquakes, which is a real change in what is being estimated and not only a loss of
precision. `bal11` adds rel=+1 at the price of three more shocks and wider intervals
(`conflict_gate` rel=0 p=0.064, rel=+1 p=0.283).

## Standing recommendation, revised

Recommendation 2 has done more than recommendation 1 would have. The sign-restricted
HonestDiD variant is now **less** urgent, because the honest two-sided bound already
survives to M̄=0.5 for `conflict_gate` and the pre-test is informative enough that the
sign argument no longer has to carry the design on its own. It remains worth running, but
as reinforcement rather than rescue.

The live question is now a different one: **`bal14` and the unbalanced 22-shock sample are
different estimands, not the same estimand measured better.** Which one the paper leads
with is an authorial decision that should be made explicitly and defended, not settled by
whichever has the smaller p-value.

---

---

# The 2013 ShakeMap cliff, recomputed

The recommendation to lead with the balanced sample rests on the claim that it sits
entirely in the well-measured ShakeMap era. That claim was carried over from
`CLAUDE.md` rather than computed, so it was recomputed here directly from the USGS
catalogue against the rasters actually on disk (M≥5.5, Indonesia, `type == earthquake`).

| Period | M≥5.5 events | With a ShakeMap | Coverage |
|---|---|---|---|
| 1990–2012 | 1,253 | 666 | **53.2%** |
| 2013–2024 | 711 | 711 | **100.0%** |

The cliff is sharper than the summary suggested. **Every year from 2013 onward is exactly
100%. Every year before is between 40.5% and 67.5%. No year sits in between.**

And the split maps almost perfectly onto the balanced sample:

| | shocks | year range | pre-2013 |
|---|---|---|---|
| `bal14` (kept) | 14 | 2015–2023 | **0** |
| dropped (onset < 6) | 13 | 2006–2013 | **12 of 13** |

So the balanced sample is not only better identified, it is better *measured*, by a
criterion with no connection to the outcome. That is what distinguishes this sample
restriction from a specification search, and it should be stated in the paper as the
reason for the restriction rather than discovered by a referee.

# Recommendation 1 executed: the three-sample table

`5. output/tables/tab_within_event_twopre_nb2005.tex`, generated by the export block now
appended to `zz_within_event_twopre_v9.do` so table and estimates cannot drift. Two
panels, `conflict_desa` and `conflict_gate`, three columns each: unbalanced [−2,+2],
balanced [−3,0], balanced [−3,+1]. Event-study coefficients above, and below them
earthquakes, N, baseline mean, joint placebo p, the Roth detectable slope, that slope as a
share of the t=0 effect, and the HonestDiD breakdown M̄.

Both outcomes are carried deliberately. `conflict_desa` is focal on substantive grounds
(the v4 decomposition), `conflict_gate` is the definition-stable series, and presenting
one without the other would let a reader suspect the choice was made on p-values.

**Two defects caught in the table builder itself**, both of the kind that produce a
plausible wrong number rather than an error:
1. The breakdown row used `r(mean)` over the surviving M̄ values instead of `r(max)`,
   printing 0.25 where the true breakdown was 0.50.
2. Columns where HonestDiD was never run (numpre=1) printed "none", which reads as a test
   that ran and failed rather than one that was not applicable. Now "---".

The table is ready to `\input`. It is **not** yet referenced in `main.tex`, because where
it belongs, and whether the balanced sample becomes the primary specification, is the
authorial decision this report recommends but does not make.

---

---

# The reporting-disruption battery

`1. dofiles/diagnostics/zz_within_event_reporting_v10.do` (new), run verified, output
`tab_within_event_reporting_v10.csv`.

**The threat.** Conflict is reported by the kepala desa in a survey enumerated in villages
physically damaged months earlier, and in this design the treatment/control boundary *is*
the damage boundary. A negative coefficient is exactly what pure reporting disruption
predicts. The paper's existing reporting-artifact placebos were built for the retired
absorbing design and do not speak to this.

**The test.** Run the identical within-earthquake specification on items reported by the
same respondent, in the same instrument, in the same enumeration visit.

| Item | unbal22 | p | bal14 | p |
|---|---|---|---|---|
| `conflict_desa` *(reference)* | −0.0135 | 0.13 | −0.0183 | 0.18 |
| `conflict_gate` *(reference)* | −0.0197 | 0.13 | −0.0294 | 0.074 |
| **`miss_share`** (enumeration quality) | **−0.0238** | 0.22 | **−0.0017** | 0.16 |
| `crime_theft` | **+0.0313** | 0.34 | **+0.0177** | 0.37 |
| `crime_robbery` | −0.0094 | 0.24 | −0.0012 | 0.89 |
| `crime_assault` | −0.0051 | 0.47 | +0.0010 | 0.91 |
| `gotong_any` | **+0.0261** | 0.13 | **+0.0253** | 0.18 |
| `gotong_high` | −0.0364 | 0.10 | −0.0332 | 0.13 |
| `siskam_build` | −0.0270 | 0.20 | −0.0303 | 0.21 |

## Verdict: the threat is reduced, not closed

**What passes cleanly.** Enumeration quality does not deteriorate above the damage
threshold. `miss_share` is flat in both samples and, if anything, *negative* (−0.0017 on
bal14, p=0.16). This is the strongest test in the battery because it assumes nothing about
behaviour: it asks only whether the same questionnaire was answered less completely. It
was not. **The mechanical version of the artifact story is ruled out.**

**What does not settle it.** The behavioural evidence points the right way but is
underpowered. `crime_theft` and `gotong_any` move opposite to conflict in both samples,
which reporting suppression cannot produce, but **neither is significant** (p ≥ 0.13).
Meanwhile `gotong_high` and `siskam_build` move *with* conflict in both samples, which a
reporting story also predicts.

**A result the project relied on does not survive here.** Theft rising `+0.061***` under
the retired absorbing design was the strongest counter-directional evidence available.
Inside the footprint contrast it falls to **+0.0313 (p=0.34)** and **+0.0177 (p=0.37)**.
The sign holds; the significance does not. Any text citing theft as decisive evidence
against a reporting artifact must be rewritten, because on the credible design it is
suggestive only.

**A correction to this file's own first output.** The battery's automated verdict
originally applied a sign-only rule and returned "ACQUIT" for both samples. That is the
same inferential error the battery exists to prevent being made about conflict itself:
declaring a finding on the strength of imprecise estimates. The rule now requires
counter-directional movement to reach p<0.10 before it counts as exoneration, counts
same-direction items explicitly, and returns SUGGESTIVE, NOT DECISIVE for both samples.

---

# The ACLED within-footprint cross-check

`1. dofiles/diagnostics/zz_within_event_acled_v11.do` (new), run verified, output
`tab_within_event_acled_v11.csv`. ACLED records events from news sources, so it cannot be
suppressed by a disrupted village administration. This is the test that was supposed to
settle the behavioural version of the reporting threat.

**Feasibility is severe.** ACLED reaches PODES waves 6–8 only (2018, 2021, 2024), so a
within-event DiD needs onset wave ≥ 7: **9 shocks**, 67,455 rows. The outcome is very rare
(base 0.26% for `d_any` against 1.88% for `conflict_desa` on the same sample).

**Same specification, two instruments, one sample** (PODES re-estimated on the
ACLED-feasible sample, or the instrument would be confounded with the sample):

| Outcome | Source | b | p | base | 95% CI |
|---|---|---|---|---|---|
| `conflict_desa` | PODES | **−0.0238** | 0.032 | 0.0188 | |
| `conflict_gate` | PODES | **−0.0371** | 0.005 | 0.0463 | |
| `d_any` | ACLED | +0.0016 | 0.35 | 0.0026 | [−0.0015, +0.0046] |
| `d_riots` | ACLED | +0.0015 | 0.41 | 0.0020 | [−0.0018, +0.0047] |
| `d_mobviol` | ACLED | +0.0012 | 0.35 | 0.0010 | [−0.0011, +0.0035] |

The PODES effects are *stronger* on this 9-shock sample than on `bal14`.

## The result is not the null it first appears to be

The file's first version reported only the minimum detectable effect and concluded
"UNDERPOWERED, a null here is silence". That reading was incomplete and was corrected:
power asks what the design *could* have detected, the realised interval asks what it *did*
exclude, and the two diverge here because the ACLED estimates landed positive.

All three ACLED intervals **exclude a proportionally equivalent decline** (2.1 to 3.1 SE
away), even though none has 80% power for an effect of that size. So ACLED does not merely
fail to confirm the PODES decline; on a proportional benchmark it contradicts it.

## Why this still does not convict the design

The rejection rests entirely on **proportional equivalence**, which is an assumption about
how the two instruments relate, not a fact. ACLED at a 0.26% base captures news-worthy
riots; PODES at 1.88% captures village-head-reported brawls. If the earthquake suppresses
small local fights that never reach a newspaper while leaving news-worthy events untouched,
both patterns follow from a genuine effect with no reporting artifact at all. Nothing in
these data pins down whether the two instruments should move proportionally under the true
effect.

**Honest verdict.** The cross-check leans against a purely real-decline interpretation and
does not exonerate the design. It cannot convict either, because the benchmark that makes
its rejection possible is itself unverified. Combined with v10 (mechanical artifact ruled
out, behavioural version unresolved), the reporting threat is now **narrowed and
characterised but still open**, and it is the most serious open question in the paper.

What would actually settle it: an outcome that is village-head-reported but has **no
plausible reporting-disruption channel in the same direction**, or SNPK, whose event
universe is closer to PODES than ACLED's is. The SNPK companion analysis exists in the
project; whether its coverage reaches these shocks is unverified.

---

## Session End

Status: Gaps 1, 2, 3, 4 closed. Recommendations 1 and 2 executed. The 2013 cliff is
computed rather than cited. Reporting-disruption battery built; mechanical artifact ruled
out, behavioural version unresolved pending an ACLED/SNPK within-footprint cross-check.

Remaining from the ranked list:
- Sign-restricted HonestDiD, now reinforcement rather than rescue.
- RI needs a spatially-structured permutation before it can be quoted.
- Rollout, cohort-size and cohort-path figures still not in `main.tex`.
- HonestDiD figures for the retired design still Jun 29 / Jul 3 vintage.
- No unconditional event-study figure.

Remaining from the ranked list:
- **Critical 2**: earthquake count still 26 / 24 / 22 / 19 across paper, table, and logs.
- **Major 4**: no HonestDiD or pre-trend power for Design C.
- **Major 5**: HonestDiD figures still Jun 29 / Jul 3 vintage.
- **Major 6**: rollout, cohort-size, cohort-path figures still not in `main.tex`.
- **Minor 7**: no unconditional event-study figure.
- **New**: the RI in v6 needs a spatially-structured permutation before it can be quoted.

LEARN tags:
- `[LEARN:inference]` `boottest` cannot follow `reghdfe` with 2+ absorbed FE sets; use FWL
  residualisation, and residualise both sides on the outcome's own non-missing sample.
- `[LEARN:inference]` Randomization inference that permutes a spatially smooth treatment
  across units destroys the spatial correlation and returns anti-conservative p-values.
  Compare against a wild cluster bootstrap before quoting an RI p.
- `[LEARN:verification]` `capture noisily` turns a hard failure into a blank cell in an
  exported CSV. Any `capture` wrapper needs a failure counter reported at the end.
- `[LEARN:tooling]` `stata-mp -b do "path with spaces"` fails `r(601)`; the path needs
  embedded quotes, `'"path"'`. And a stata-mcp call that exceeds 120s can fire the
  do-file twice, silently doubling postfile output.

LEARN tags:
- `[LEARN:inference]` `boottest` cannot follow `reghdfe` with 2+ absorbed FE sets.
  The project has hit this three times and documented the `areg` + `i.wave` workaround
  twice, yet v6 reintroduced it. Check for the workaround before writing any new
  `boottest` call.
- `[LEARN:verification]` `capture noisily` around an estimation command turns a hard
  failure into a missing cell in an exported CSV. Any `capture` wrapper needs an
  explicit failure counter that the do-file reports at the end.
