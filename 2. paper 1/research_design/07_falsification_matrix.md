# Gate 7 — Falsification and Robustness Matrix

**Date** 2026-08-13

Eleven tests, each tied to one named threat. Every entry states what result would raise
confidence and what result would undermine the design — specified **in advance**, so the
answer cannot be re-read after the fact.

This is deliberately short. A robustness zoo is evidence of an unresolved design, not of a
robust one.

---

## Tier 1 — Tests that can kill the design

### F1. Horizon heterogeneity

| | |
|---|---|
| **Threat** | The pooled estimate averages effects measured 0.2 to 33.1 months after the shock. If the effect varies with horizon, the pooled number is a weighted average with weights set by the earthquake calendar, not a parameter. |
| **Test** | Estimate the within-earthquake effect separately by stack horizon (short ≤ 12 months, medium 12–24, long > 24), using the horizon table in Gate 4. Also enter horizon as a continuous stack-level moderator. |
| **Raises confidence** | Effects of the same sign across horizon bands, ideally declining in magnitude with horizon — a decay pattern consistent with a real disaster shock. |
| **Undermines the design** | The effect concentrated in the long-horizon band, or changing sign across bands. Both would mean the estimate is not a treatment effect at a defined horizon. This is the pattern that killed the panel design, where the "effect" appeared only at 24–36 months. |
| **Status** | **Not run. Highest priority.** |

### F2. Future exposure predicting past conflict

| | |
|---|---|
| **Threat** | Villages about to be shaken may differ in conflict trajectory from villages not about to be shaken. |
| **Test** | Include shaking in the 12 months and 12–24 months *after* enumeration. Future shaking cannot cause conflict already reported in a closed window. |
| **Raises confidence** | Lead coefficients indistinguishable from zero, individually and jointly. |
| **Undermines the design** | Non-zero leads of magnitude comparable to the effect. |
| **Status** | **RUN on the panel design — it FAILED.** `conflict_desa`: +0.0076 (p = 0.020) at 12–24 months ahead, −0.0087 (p = 0.029) at 0–12 ahead, joint p = 0.0056. `conflict_intergroup` joint p = 0.023. This is why the panel design was rejected. **The same test must now be run inside the within-earthquake design**, using shocks that strike a stack's villages after the stack's own rel = 0 wave. |

### F3. Reporting artefact — behavioural version

| | |
|---|---|
| **Threat** | The outcome is reported by the head of a village that was physically damaged, and the treatment/control boundary is the damage boundary. Reporting disruption predicts the same negative sign as a real decline. |
| **Test** | Same specification applied to items from the same respondent, same instrument, same visit, chosen so that a reporting story and a real-effect story predict *different* signs. Plus an outcome that does not pass through the village head. |
| **Raises confidence** | Items that should rise after a disaster (theft, mutual-aid activity) rising significantly, while conflict falls. |
| **Undermines the design** | All same-respondent items moving in the same direction as conflict. |
| **Status** | **Partially run, unresolved.** The mechanical version is closed: same-respondent item non-response is flat or negative across the threshold (−0.0238, p = 0.22; −0.0017, p = 0.16). The behavioural version is not: theft (+0.031/+0.018) and mutual aid (+0.026/+0.025) move counter to conflict but none is significant (p ≥ 0.13), while high-intensity mutual aid (−0.036/−0.033) and neighbourhood-watch construction (−0.027/−0.030) move *with* conflict, which a reporting story also predicts. Note explicitly: the theft result of +0.061\*\*\* under the retired absorbing design does **not** survive into the credible design and must not be cited as decisive. |

### F4. Independent outcome source

| | |
|---|---|
| **Threat** | Same as F3, approached from outside PODES. |
| **Test** | Re-estimate the within-earthquake design on a conflict measure not reported by the village head. |
| **Raises confidence** | A decline of proportionally similar size in an independent source. |
| **Undermines the design** | A precisely estimated zero, or an increase, in a source with adequate power. |
| **Status** | **Run on ACLED, inconclusive by construction.** Feasible on 9 shocks; ACLED base 0.26% against 1.88% for `conflict_desa` on the same sample. PODES re-estimated on the ACLED sample is *stronger* (`conflict_desa` −0.0238, p = 0.032). ACLED estimates are positive and small; their CIs exclude a proportionally equivalent decline, but that rejection rests on **proportional equivalence, which is an assumption**. If quakes suppress small local brawls that never reach a newspaper, both patterns follow from a real effect. Verdict: leans against a pure artefact, does not exonerate, cannot convict. **The remaining route is a village-level SNPK panel** on the 13 pre-2015 shocks — the raw files carry village identifiers. Cost is real (18 yearly files, fuzzy name matching) but this is the single most valuable unbuilt object in the project. |

---

## Tier 2 — Tests of the exposure measure

### F5. Alternative MMI thresholds

| | |
|---|---|
| **Threat** | MMI ≥ VI is a convention. If the result exists only at exactly VI, it is a cut-point artefact. |
| **Test** | Re-estimate at MMI ≥ V and ≥ VII, and with a flexible binned dose. |
| **Raises confidence** | Monotone gradient — larger effects at higher thresholds, consistent with a dose-response. |
| **Undermines the design** | An effect at VI only, with nothing at V or VII. |
| **Status** | `d5_w1` and `d7_w1` exist in the windowed file; binned dose not run inside the stacked design. |

### F6. PGA-derived intensity

| | |
|---|---|
| **Threat** | ShakeMap MMI is itself a model output; measurement error attenuates. |
| **Test** | Re-estimate using PGA converted to intensity (Wald et al. 1999), ideally with a second conversion (Worden et al. 2012). |
| **Raises confidence** | Same sign and comparable magnitude under an independent conversion. |
| **Undermines the design** | Result present under one conversion only. |
| **Status** | Wald 1999 implemented. **PGV does not exist anywhere in the pipeline — any PGV claim must be removed or the variable built.** |

### F7. Coverage flag instead of silent zeros

| | |
|---|---|
| **Threat** | `MMI = 0` conflates "outside every footprint" with "no ShakeMap exists", at three code layers, with no flag surviving into the panel. Pre-2013 availability is 53.2% and rises with magnitude from 48.4% to 93.2%. |
| **Test** | Carry an event-count/coverage flag into the panel; re-estimate on measured-exposure-only observations; restrict to 2014+ where coverage is 100%. |
| **Raises confidence** | Stable estimate once false zeros are removed. |
| **Undermines the design** | An estimate that exists only when unmapped villages are pooled into the control group. |
| **Status** | Not done. The within-earthquake design is largely insulated — stacks are built only from mapped events — but the coverage flag should exist regardless. |

---

## Tier 3 — Tests of the comparison

### F8. Within-footprint pre-period balance and event-time placebo

| | |
|---|---|
| **Threat** | Villages nearer the epicentre may be on different conflict trajectories. |
| **Test** | Event-time coefficients at rel = −2 and rel = −3, jointly tested, plus Roth (2022) pre-trend power and HonestDiD sensitivity. |
| **Raises confidence** | Flat pre-period *and* a pre-test with power to detect trends smaller than the effect. |
| **Undermines the design** | A significant pre-coefficient, or breakdown at low Mbar. |
| **Status** | **Run, and this is the binding constraint.** With one pre-period the placebo could only detect trends 2.3–5.2× the effect — the comfortable p-values carried almost no information. Widening to two pre-periods cut the Roth 50%-power slope roughly six-fold (`conflict_desa` 0.0277 → 0.0044; bias/effect 2.78 → 0.25–0.31), at the cost of 14 shocks. rel = −3 is essentially zero (−0.0003, p = 0.95); the bump sits only at rel = −2 and joint placebo tests do not reject (p = 0.26–0.40). **Sign restrictions in HonestDiD remain the unused defence**: the two-sided relative-magnitude variant permits exactly the violation that would manufacture the result, while the observed pre-trend runs the *other* way and would attenuate it. Run the sign/monotonicity-restricted variant. |

### F9. Leave-one-shock-out and tectonic clustering

| | |
|---|---|
| **Threat** | Padang and Pidie Jaya supply over 1,000 treated villages each while several stacks supply 12–17. Aceh and North Sumatra are 70.4% of exposure mass and share a fault system. |
| **Test** | Drop each shock in turn; then cluster on tectonic group rather than event. |
| **Raises confidence** | Estimate stable to dropping any single shock; survives clustering on ~8–12 tectonic groups. |
| **Undermines the design** | Result driven by one or two stacks, or dying under tectonic clustering. |
| **Status** | Not run. Mandatory. |

### F10. Within-stack SUTVA

| | |
|---|---|
| **Threat** | Control villages are inside the same footprint, adjacent to treated ones, and are the units most exposed to displacement and relief reallocation. |
| **Test** | Distance-to-nearest-treated gradient within each stack's control group; donut specifications at two radii. |
| **Raises confidence** | Flat gradient among controls; estimate stable across donut radii. |
| **Undermines the design** | Controls nearest the damage zone differing systematically — the contrast is then partly treated-versus-treated. |
| **Status** | Not run. |

### F11. Structure-preserving randomisation inference

| | |
|---|---|
| **Threat** | With 14–27 clusters, asymptotic inference is unreliable. |
| **Test** | Rotate or translate the shaking field over the same geography and re-estimate; store all permuted coefficients. |
| **Raises confidence** | Observed coefficient in the tail of a null whose dispersion matches the clustered standard error. |
| **Undermines the design** | Observed coefficient inside the bulk of the permuted null. |
| **Status** | Not run. **Naive within-footprint permutation was run and is invalid** — the permuted null is 4–5× too narrow (SD ratio 0.19–0.24). Its p = 0.0033 must never be cited. |

---

## Tests explicitly NOT to run

| test | why not |
|---|---|
| Volcanic-hazard-zone placebo | The analysis panel is 100% KRB Medium/High; there is no outside-zone group in it. Also, "the earthquake should not affect volcanic zones" is not a clean exclusion — the zones overlap geographically. |
| Duration / hazard decomposition of conflict onset and recurrence | Already tried; was pure mean reversion; removed. Do not reinstate. |
| Additional cluster levels chosen after seeing standard errors | Clustering must follow the identifying variation, which is the shock. |
| More outcome variants | `conflict_suku` (base 0.0007) and `conflict_gate_only` (base 0.00023) cannot support inference at any available sample size. |
| Naive permutation inference | Invalid, diagnosed, and must not appear in the paper. |

---

## Priority order

1. **F1** horizon stratification — could invalidate the primary estimate today
2. **F2** future-exposure placebo inside the stacked design — the test that killed the panel design
3. **F9** leave-one-shock-out and tectonic clustering — cheap, and the shock count is the weakest number in the paper
4. **F8** sign-restricted HonestDiD — the unused defence on the binding constraint
5. **F10** within-stack SUTVA
6. **F4** village-level SNPK — expensive, highest value for the open reporting threat
7. F5, F6, F7, F11 — supporting
