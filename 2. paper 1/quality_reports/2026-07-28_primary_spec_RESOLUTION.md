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

## Addendum: the covariates were also bad controls

The wave-deletion defect was only half the problem. Regressing each covariate on
`D_treat` itself (village and wave fixed effects, baseline controls, clustered by
village) shows that exposure **moves three of the seven**:

| Covariate | b | SE | p | Untreated mean | Relative |
|---|---|---|---|---|---|
| Primary schools | **+0.1139** | 0.0204 | <0.0001 | 2.545 | +4.5% |
| Asphalt road | **+0.0379** | 0.0067 | <0.0001 | 0.737 | +5.1 pp |
| Police post | **−0.0131** | 0.0042 | 0.0020 | 0.125 | −10.4% |
| HH electricity | +0.0036 | 0.0025 | 0.156 | 0.985 | — |
| Health centre | +0.0036 | 0.0050 | 0.476 | 0.425 | — |
| Internet | +0.0044 | 0.0055 | 0.423 | 0.217 | — |
| Distance to capital | −0.1268 | 0.2648 | 0.632 | 33.85 | — |

The signs matter. Schools and roads *rise* after exposure: this is reconstruction,
not damage. Police presence *falls* by a tenth. Conditioning on lagged values of
these variables therefore closes the post-disaster reconstruction channel, which is
one of the most plausible explanations for the conflict decline itself. Lagging does
not help, because `D_treat` is absorbing: for a village already treated at *t*−1,
the lagged covariate at *t* is a post-treatment quantity.

**Resolution: covariates enter as baseline (PODES 2003, August 2002) values
interacted with wave dummies.** Baseline values are pre-treatment by construction, so
they are admissible even for the responsive variables. The responsive variables
additionally enter the mechanism section as *outcomes*
(`tab_mech_ctrlvars_nb2005.tex`), where their response is the finding rather than a
nuisance.

Control ladder, `conflict_any`, absorbing `D_treat`:

| Spec | b | SE | p |
|---|---|---|---|
| No controls (immune) | −0.01120 | 0.00251 | <0.0001 |
| Baseline(2005) × wave (immune) | −0.01043 | 0.00261 | 0.0001 |
| **Baseline(2002) × wave (adopted)** | **−0.01232** | **0.00256** | **<0.0001** |
| Lagged covariates (contaminated) | −0.01857 | 0.00326 | <0.0001 |

Baseline 2002 is preferred over baseline 2005 because it is contaminated for only
793 of 9,158 ever-treated villages (8.7%) versus 4,681 (51.1%).

### The episodic specification recovers

The `d6_w1` estimate whose collapse triggered this entire investigation returns once
the covariates are fixed:

| | b | SE | p | N |
|---|---|---|---|---|
| Old panel, lagged covariates | −0.0090 | 0.0031 | 0.003 | 243,440 |
| New panel, lagged covariates | −0.0032 | 0.0032 | 0.325 | 245,657 |
| **New panel, baseline covariates** | **−0.0084** | **0.0029** | **~0.004** | **289,303** |

`conflict_warga` is likewise significant at −0.0052 (SE 0.0025). The collapse was
never about West Sumatra.

### Knock-on: the heterogeneity results were also contaminated

`09_mechanism_het_nb2005.do` used `z_L_police` and `z_L_rd_asph` as moderators while
`$ctrl_base` contained `L_police` and `L_rd_asph` — the same variable entered twice,
and the moderator was itself a post-treatment quantity that exposure moves. With
baseline moderators and the moderator's own baseline excluded from the controls:

| Moderator | Before | After |
|---|---|---|
| Police post | −0.0096\*\*\* ("monitoring channel") | **−0.00003, t = −0.01** |
| Asphalt road | null | **−0.0061, t = −2.48** |
| Distance to capital | null | **+0.0061, t = +2.10** |

The paper's "monitoring/police channel" claim does not survive. What replaces it is
coherent: the conflict-reducing effect is concentrated in better-connected villages,
which is consistent with reconstruction reaching them.

## Required follow-up

1. Change the primary specification in the analysis do-files to missing-indicator
   controls, and re-run the master so every downstream table uses the full panel.
2. Every estimate in the paper currently inherits the truncated sample. The full
   battery must be recomputed, not just the headline.
3. Disclose the specification issue in the paper. A covariate set that deletes a wave
   and doubles the estimate is a methodological finding worth reporting, and it
   strengthens rather than weakens the contribution.
