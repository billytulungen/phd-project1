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

## Session End

Status: Audit complete. No files modified; read-only.

Open questions:
- Does `zz_within_event_wcb_v6b.do` actually clear `boottest`? Unrun as of 18:30.
- Which earthquake count is correct for Design C after the Tier-B re-run?

LEARN tags:
- `[LEARN:inference]` `boottest` cannot follow `reghdfe` with 2+ absorbed FE sets.
  The project has hit this three times and documented the `areg` + `i.wave` workaround
  twice, yet v6 reintroduced it. Check for the workaround before writing any new
  `boottest` call.
- `[LEARN:verification]` `capture noisily` around an estimation command turns a hard
  failure into a missing cell in an exported CSV. Any `capture` wrapper needs an
  explicit failure counter that the do-file reports at the end.
