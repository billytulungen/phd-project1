# Resolution: the crisis was a specification defect, not a data defect

Date: 2026-07-28
Supersedes the framing in `2026-07-27_westsumatra_recovery_RESULT.md` and
`2026-07-28_nagari_decision_REPORT.md`.
Do-file: `1. dofiles/verif_E_primary_spec.do`. Log: `2. log/verif_E_primary_spec.log`
(0 errors, opened 08:04:52, closed 08:07:30).

All figures below are from live Stata MCP execution, StataNow/MP 19.5.

---

## The defect

`$ctrl_base` consists entirely of **lagged** covariates
(`L_any_hh_elec L_rd_asph L_internet L_police L_pusk_avail L_n_schl_prm L_dist_district_cap`).
Lags do not exist at the first wave. Conditioning on them therefore **silently deletes
the entire first wave**: 53,544 observations, 17.9% of the in-sample panel.

The surviving 82.1% of the panel produces a materially different paper.

## The specification ladder, `conflict_any`, absorbing `D_treat`

| Spec | b | SE | p | N |
|---|---|---|---|---|
| No controls, full panel | −0.01120 | 0.00251 | <0.0001 | 299,201 |
| **Controls + missing indicators, full panel** | **−0.01150** | **0.00251** | **<0.0001** | **299,201** |
| No controls, first wave dropped | −0.01609 | 0.00310 | <0.0001 | 245,657 |
| `$ctrl_base` (first wave dropped) | −0.01857 | 0.00326 | <0.0001 | 245,657 |

The top two are nearly identical; the bottom two are nearly identical. The covariates
are not what moves the estimate. Losing the first wave is. Coding the controls with
missing indicators retains both the covariates and the wave, and is the recommended
primary specification.

**The resulting magnitude, −0.0115, is exactly the "1.1 percentage points" the paper
already claims.** The outlier was −0.0188, not the paper's prose.

## Three symptoms, one cause

Everything that looked like a separate crisis over 2026-07-27 was the same defect.

### 1. Parallel trends

| Sample | Joint lead test | Verdict |
|---|---|---|
| First wave dropped | F(2, 42285) = 3.54, p = 0.029 | fails |
| **Full panel** | **F(3, 42742) = 2.41, p = 0.065** | **passes** |

The pre-trend failure was an artifact of the truncated sample. Restoring the first
wave restores parallel trends.

Direction of the residual pre-movement was tested, not asserted: adding
cohort-specific linear trends **increases** the estimate to **−0.02347** (SE 0.00422).
Pre-treatment movement therefore works *against* the finding; the uncontrolled
estimate understates the effect rather than manufacturing it.

### 2. The nagari question

On the full-panel specification the entire controversy disappears:

| Sample | b | SE | p |
|---|---|---|---|
| Full panel, nagari included | −0.01120 | 0.00251 | <0.0001 |
| Nagari excluded | −0.01122 | 0.00257 | <0.0001 |
| Nagari differential | −0.00126 | 0.00963 | **0.896** |

The two estimates differ in the fifth decimal. **No decision about nagari is
required**, because the choice changes nothing. The apparent +0.0338 nagari anomaly
of 2026-07-27 existed only in the wave-1-dropping specification.

### 3. TWFE versus CS(2021)

| Estimator | Sample | ATT | SE | p |
|---|---|---|---|---|
| CS(2021) | first wave dropped | −0.00782 | 0.00506 | 0.123 |
| **CS(2021)** | **full panel** | **−0.00875** | **0.00390** | **0.025** |
| TWFE `D_treat` | full panel | −0.01150 | 0.00251 | <0.0001 |

CS was run with `$ctrl_base` and so lost the first wave too. On the full panel it is
significant and agrees with TWFE in sign and order of magnitude. CS remains smaller,
which is expected: it discards the already-treated comparisons that TWFE retains.

## Status of the earlier reports

- The 2026-07-27 conclusion that the headline "no longer holds" tested `d6_w1`, an
  episodic secondary specification, on the truncated sample. It does not describe the
  paper's primary estimand.
- The nagari decision report's finding stands as description but its significance was
  overstated: the anomaly is specification-conditional, not a measurement problem.
- The West Sumatra cleaning fix itself remains correct and is not implicated. Its
  built-in cross-validation (jorong-aggregated gate versus the nagari questionnaire's
  own gate, 0.0617 vs 0.0617, zero of 648 nagari disagreeing) is unaffected.

## Required follow-up

1. Change the primary specification in the analysis do-files to missing-indicator
   controls, and re-run the master so every downstream table uses the full panel.
2. Every estimate in the paper currently inherits the truncated sample. The full
   battery must be recomputed, not just the headline.
3. Disclose the specification issue in the paper. A covariate set that deletes a wave
   and doubles the estimate is a methodological finding worth reporting, and it
   strengthens rather than weakens the contribution.
