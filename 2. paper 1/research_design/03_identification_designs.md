# Gate 3 — Mapping the Identifying Variation

**Date** 2026-08-13

Each design is evaluated on: identifying variation, counterfactual, estimand, key
assumptions, main threat, empirical diagnostic, and what would falsify it. Diagnostics run
in this session are reported with their actual numbers.

---

## DESIGN A — First-exposure / staggered DiD

**Identifying variation** Differences in the *timing* of a village's first MMI ≥ VI shock.

**Counterfactual** What a village's conflict rate would have been had its first damaging
shock not yet arrived, proxied by not-yet-treated and never-treated villages.

**Estimand** ATT of ever having been damaged, averaged over cohorts and elapsed times.

**Key assumptions** Parallel trends between seismic zones; correct cohort assignment;
absorbing treatment; no anticipation.

**Main threat** Cohort assignment is measured with error that is *selected on treatment
intensity*. Pre-2013 ShakeMap availability is 53.2% and rises monotonically with magnitude
(48.4% at M5.5–5.9 → 93.2% at M7.0+). A village shaken by an unmapped moderate quake is
coded not-yet-treated and enters the control group.

**Empirical diagnostic** Cohort sizes in the analysis sample: g2 (2005) = 9,856,
g3 = 880, g4 = 1,145, **g5 = 37**, g6 = 203, g7 = 721, g8 = 221. 75% of ever-treated
villages are treated at wave 1. Prior overlap work put the g5 control effective sample size
at 3.5% of nominal and g7 at 41%.

**What would falsify it** Cohort effects that flip sign by calendar wave rather than by
event time. **This has already been observed**: the 2018 cohort is significantly positive
and the 2021 cohort significantly negative, replicated across four anchors.

**Verdict: REJECTED.** Not a marginal call — it fails on treatment definition, on cohort
measurement, and on its own falsification test.

---

## DESIGN B — Window-specific (horizon-aligned) shock exposure

**Identifying variation** Within-village variation in whether a damaging shock occurred in
a *specific 12-month band* before enumeration, conditional on village and wave FE.

**Counterfactual** The same village in a wave where no shock fell in that band.

**Estimand** β_k, the effect of a shock at horizon *k* on conflict reported in the closing
12-month window.

**Key assumptions** Conditional on village and wave FE, which band a shock lands in is
unrelated to the village's conflict trajectory.

**Empirical diagnostic — run this session.** Distributed lag, village FE + wave FE,
clustered on village, N = 303,457 (260,106 for `conflict_desa`, which begins in 2008):

| outcome | base | w0 (0–12 mo) | w1 (12–24) | w2 (24–36) | w3 (36–48) |
|---|---|---|---|---|---|
| conflict_gate | 0.0311 | +0.0021 (0.199) | −0.0065 (0.026) | **−0.0184 (0.000)** | +0.0015 (0.413) |
| conflict_intergroup | 0.0256 | −0.0019 (0.223) | −0.0030 (0.257) | **−0.0219 (0.000)** | −0.0005 (0.786) |
| conflict_desa | 0.0126 | −0.0058 (0.050) | −0.0002 (0.928) | **−0.0198 (0.000)** | −0.0010 (0.413) |
| conflict_warga | 0.0162 | −0.0016 (0.218) | −0.0021 (0.342) | **−0.0076 (0.007)** | +0.0007 (0.588) |

*p-values in parentheses.*

**The shape is wrong.** A disaster shock on conflict should be largest close to the event
and decay. This profile is flat at 0–12 months, small at 12–24, largest at 24–36, and gone
at 36–48. That is not a decay pattern; it is a spike at one horizon.

**Main threat, and it is confirmed.** Decomposing the w2 coefficient by wave
(`conflict_gate`, w2 interacted with wave):

| wave supplying the w2 cell | n villages | b | p |
|---|---|---|---|
| 2005 | 156 | −0.0001 | 0.966 |
| 2008 | 25 | +0.0335 | 0.390 |
| 2011 | 309 | +0.0034 | 0.795 |
| **2014** | 698 | **−0.0137** | **0.000** |
| 2018 | 92 | +0.0298 | 0.332 |
| **2021** | 769 | **−0.0418** | **0.000** |
| 2024 | 49 | −0.0239 | 0.397 |

The pooled w2 estimate is **two cells**: the 2014 wave (Wharton Basin 2012) and the 2021
wave. The 2021 cell is the largest, and the 2021 recall window is **May 2020 – May 2021**,
the pandemic year, into which Palu and Lombok 2018 happen to land at a 19–33 month horizon.
At the same nominal horizon, other waves give coefficients of the opposite sign. A stable
causal parameter does not behave this way.

**Falsification test — future exposure predicting past conflict.** Built this session from
`mmi_event_native_b2005.csv`: `d6_f1` = MMI ≥ VI in the 12 months *after* enumeration
(1,855 village-waves), `d6_f2` = months 12–24 after (2,613). Future shaking cannot cause
conflict already reported in a closed window, so these must be zero.

| outcome | d6_f2 (future 12–24) | d6_f1 (future 0–12) | joint F-test |
|---|---|---|---|
| conflict_gate | **+0.0083** (p=0.050) | −0.0033 (p=0.531) | p = 0.120 |
| conflict_intergroup | **+0.0108** (p=0.007) | −0.0029 (p=0.567) | **p = 0.023** |
| conflict_desa | **+0.0076** (p=0.020) | **−0.0087** (p=0.029) | **p = 0.0056** |

**The test fails.** Lead coefficients are of the same order of magnitude as the estimated
effects (+0.008 to +0.011 against −0.018 to −0.022), and the joint test rejects for the
focal outcome at p = 0.006.

**CORRECTED 2026-08-13 after referee review.** An earlier version of this section said "the
leads are positive, so the confounding would attenuate rather than manufacture the negative
result". **That is false for the focal outcome.** For `conflict_desa` the *near* lead is
`d6_f1 = −0.0087, p = 0.029` — significantly **negative**, the same sign as the claimed
effect and roughly 70% of its magnitude. Villages about to be shaken within 12 months
already report less village-versus-village conflict. That is the pattern that *manufactures*
a negative finding, not one that attenuates it.

The correct reading of the table is that the leads reject in **both** directions: positive
at the 12–24 month lead, negative at the 0–12 month lead for the focal outcome. The joint
rejection is not a one-sided attenuation story.

**Robustness of the lead failure, run after the referee flagged a mechanical explanation.**
The obvious alternative is that lead exposure proxies for past exposure through Sumatran
aftershock sequences. Restricting to village-waves with **no** exposure in any of w0–w3
(N = 280,674) makes the failure *stronger*, not weaker:

| outcome | d6_f2 | d6_f1 | joint |
|---|---|---|---|
| conflict_gate | +0.0119 (p=0.030) | −0.0036 (p=0.549) | p = 0.080 |
| conflict_intergroup | +0.0155 (p=0.003) | −0.0035 (p=0.540) | p = 0.0088 |
| conflict_desa | +0.0121 (p=0.007) | **−0.0095 (p=0.030)** | **p = 0.0027** |

Dropping wave 2021 entirely also leaves the lead rejection intact for the focal outcome
(joint p = 0.0047) while collapsing the gate's w2 coefficient to −0.0030 (p = 0.500) — a
further sign that the panel "effect" was the 2021 cell.

**Still unresolved** (OQ-010): whether the 6.0% zero-filled merge or cross-wave band overlap
contributes. But the two most likely mechanical channels have now been tested and do not
explain it.

**Verdict: REJECTED as primary.** Fixing the timing does not fix the comparison. Retain the
distributed lag as a **diagnostic** and report the lead test in the paper — it is the
cleanest available evidence on why the across-village panel comparison cannot be trusted,
and it is stronger than a conventional pre-trend test because it does not rely on the
parallel-trends framing at all.

---

## DESIGN C — Continuous dose-response in MMI

**Identifying variation** Variation in the level of shaking, treated as continuous.

**Counterfactual** A village at the same location with lower realised ground motion.

**Estimand** dE[conflict]/dMMI.

**Support** (in-sample, verified). Village-event MMI: 51.7% of rows in [3,4), 12.3% in
[4,5), 2.3% in [5,6), 0.79% in [6,7), 0.30% at 7+. Village-wave regressor support for
`mmi_w1`: 48.7% in (0,4), 14.3% in [4,5), 2.4% in [5,6), 0.84% in [6,7), 0.37% at 7+, and
**36.7% at exactly zero, which includes no-raster fills**.

**Main threat** Two, and they compound. (i) `MMI = 0` conflates "outside every footprint"
with "no ShakeMap exists", at three separate code layers
(`06_build_exposure_windowed_p2005.py:60`, `00b_build_analysis_panel_nb2005.do:95-96`,
`gis/04_mmi_merge.do:409-410`), with **no coverage flag carried into the panel**. (ii) The
mass of the distribution sits at MMI III–V, far below any damage threshold, so a linear
dose coefficient is identified largely off variation where no physical damage occurs.

**Empirical diagnostic** Within-footprint spread for the five largest shocks is ample —
p25–p95 of 3.49–7.20 (Aceh 2004, sd 1.53), 4.49–7.74 (Nias 2005, sd 1.48), 3.94–7.09
(Padang 2009, sd 1.10), 3.54–7.34 (Pidie Jaya 2016, sd 1.36). So dose variation exists;
the question is whether it is exogenous, which is Design D's question.

**What would falsify it** A dose-response that is driven entirely by the sub-damage range,
or that reverses when no-raster zeros are excluded.

**Verdict: NOT a standalone design.** Use dose *within* Design D, where the zeros are not
in the sample and the comparison is inside a single footprint. Do not impose linearity;
report a threshold specification and a flexible bin specification side by side.

---

## DESIGN D — Within-earthquake spatial comparison

**Identifying variation** Among villages inside the same earthquake's footprint, some are
shaken above the damage threshold and some only feel it. The variation is cross-sectional
within a shock and is realised by rupture geometry, distance, depth, and site conditions.

**Counterfactual** A village in the same footprint, in the same calendar wave, in the same
broad region, shaken below the damage threshold.

**Estimand** Effect of crossing the damage threshold on subsequently reported communal
conflict, among villages that all felt the earthquake.

**Key assumptions** Conditional on stack × village and stack × wave fixed effects,
within-footprint intensity is unrelated to the village's *counterfactual* conflict trend.
Note this is much weaker than "MMI is randomly assigned" — it permits MMI to be correlated
with village *levels*, which the village FE absorb.

**Why this design is different in kind.** Treated and control villages share the shock, the
date, and the wave. Every wave-specific confounder that destroyed Designs A and B — the
pandemic, national policy changes, the questionnaire's evolving subtype list, regional
economic cycles — is differenced out **by construction**, not by assumption. This is the
direct answer to the failure diagnosed in Design B.

**Existing implementation.** 27 shocks from 28 catalogue events, after merging events within
7 days with ≥ 0.50 footprint overlap (only Bengkulu 2007 M8.4 + M7.9 merges). Two working
samples: **unbal22** (22 shocks with a rel = −2 cell) and **bal14** (14 shocks balanced on
event times −3..0, all 2015–2023, zero pre-2013).

**Main threats, in order.**

1. **The outcome instrument is itself treated.** The treatment/control boundary is the
   damage boundary, and conflict is reported by the head of a village that was damaged.
   Pure reporting disruption predicts the same negative sign. The mechanical version is
   ruled out — the share of same-respondent items missing is flat or negative across the
   threshold (−0.0238, p = 0.22; −0.0017, p = 0.16). The behavioural version is not.
2. **Within-footprint MMI is not randomly assigned.** It correlates with epicentral
   distance, depth, fault geometry, terrain, and site amplification — and those correlate
   with settlement patterns, elevation, coastal position, and urbanisation. Village fixed
   effects handle time-invariant level differences; they do not handle differential trends.
3. **Sensitivity, not the point estimate, is the binding constraint.** With one pre-period
   the placebo could only detect trends 2.3–5.2× the effect. Widening to two pre-periods
   improved the Roth 50%-power slope roughly six-fold (0.0277 → 0.0044 for `conflict_desa`)
   at the cost of dropping to 14 shocks. HonestDiD relative-magnitude breakdown remains
   low.
4. **Thin identifying mass in several stacks.** Villages at MMI ≥ VI per shock in bal14
   include stacks with 12, 14, 16 and 17 villages. Leave-one-shock-out is mandatory.

**Empirical diagnostic** Per-stack `n_strong`; the horizon of each stack; balance of
pre-period conflict across the threshold within footprint; leave-one-shock-out.

**What would falsify it** A within-footprint placebo at event time −2 or −3 that is
significant and of the same magnitude as the effect; or a dose gradient that survives
conditioning on epicentral distance being flat, indicating the gradient is distance and not
shaking.

**Verdict: PRIMARY candidate.**

---

## DESIGN E — Local spatial comparison (narrow bandwidth around the damage contour)

**Identifying variation** Villages within a short distance of each other but on opposite
sides of the MMI VI contour.

**Counterfactual** The immediately adjacent village just below the threshold.

**Estimand** A local effect at the damage contour.

**Main threat** Proximity is not randomisation. MMI contours are smooth functions of
distance and geology, so villages on opposite sides differ systematically in exactly the
covariates that predict settlement and economic structure. The contour is also drawn by an
interpolation model, so the "discontinuity" is partly an artefact of the ShakeMap smoothing
kernel — there is no physical discontinuity in ground motion at MMI VI.

**Verdict: ROBUSTNESS ONLY.** Use as a bandwidth restriction inside Design D
(kecamatan × stack fixed effects, or a distance-band restriction), never as a standalone
identification claim, and never described as a regression discontinuity.

---

## DESIGN F — Shock / shift-share (Bartik) structure

**Assessed and rejected on structure, not on taste.** A shift-share design needs a
predetermined exposure share vector and a set of shocks whose incidence is plausibly
exogenous conditional on those shares. Here there is no meaningful share vector: a village
is not partially allocated across earthquakes in fixed pre-period proportions. Seismic
hazard (KRB) could serve as a share, but it is a single scalar and is already used as the
sample restriction, so the design would collapse to "hazard × time", which is a
difference-in-differences in hazard, not a shift-share.

Forcing this frame would import the Borusyak–Hull–Jaravel / Goldsmith-Pinkham–Sorkin–Swift
machinery without the structure it requires.

**Verdict: REJECTED.**

---

## Summary of Gate 3

The panel-wide comparison — whether coded as absorbing first exposure (A) or as
horizon-aligned episodic exposure (B) — fails an explicit placebo. Future earthquakes
predict already-reported conflict at a magnitude comparable to the estimated effect. The
failure is not about timing, because Design B fixed the timing and failed anyway. It is
about the comparison group: villages in Indonesia's seismic zones that are about to be
shaken are not on the same conflict trajectory as those that are not.

Only Design D removes that comparison from the estimator by construction. Everything else
is either a diagnostic (B), a component (C, E), or structurally inapplicable (F).
