# Gate 5 — The Preferred Design

**Date** 2026-08-13

Selection criteria, in the order the referee will apply them: clarity of estimand,
credibility of the counterfactual, compatibility with PODES timing, measurement quality,
strength of identifying variation, common support, spatial-dependence handling,
interpretability, defensibility. **Statistical significance is not a criterion and was not
consulted in this ranking.**

---

## Comparison table

Scores 1–5, 5 best.

| criterion | A: absorbing staggered | B: horizon-aligned panel | C: continuous dose | **D: within-earthquake** | E: local spatial | F: shift-share |
|---|---|---|---|---|---|---|
| Estimand clarity | 2 | 4 | 2 | **4** | 3 | 1 |
| Timing compatibility | 1 | **5** | 2 | **4** | 3 | 1 |
| Identification credibility | 1 | 2 | 2 | **4** | 3 | 1 |
| Measurement credibility | 1 | 3 | 1 | **4** | 3 | 1 |
| Support / power | 2 | 4 | 3 | **2** | 2 | 1 |
| Spatial credibility | 2 | 2 | 2 | **4** | 3 | 1 |
| Inference feasibility | 3 | 4 | 3 | **2** | 2 | 1 |
| Interpretability | 3 | **5** | 2 | 4 | 3 | 1 |
| **Referee defensibility** | **1** | **2** | **1** | **4** | 2 | 1 |
| **Total (of 45)** | **16** | **31** | **18** | **32** | **24** | **9** |

Design B scores nearly as high as D and beats it on timing, power, and inference. It loses
on the two criteria that decide the paper — identification credibility and referee
defensibility — because its falsification test fails. A design that is clean, powerful,
interpretable, and confounded is not a candidate.

---

## PRIMARY DESIGN

**Within-earthquake intensity contrast, stacked by shock, with an explicit horizon.**

**Estimand.** The effect of crossing the damage threshold on the probability that a village
head reports communal conflict in the 12-month window ending at enumeration, among villages
that all felt the same earthquake, at a stated horizon after that earthquake.

**Specification.**

- One stack per shock; village appears in a stack if it lies in that shock's footprint.
- Event time `rel = wave_num − onset_wave`, window `[−3, +2]` where balance permits.
- Treatment: `D_strong = 1` if village MMI ≥ VI in that shock, with the within-stack centred
  continuous dose reported alongside.
- Fixed effects: stack × village and stack × wave.
- Inference: clustered on shock, with wild cluster bootstrap as the authoritative p-value.
- **New requirement:** the horizon of each stack (months from shock to the end of the rel = 0
  recall window, tabulated in Gate 4) enters as a reported dimension — either as a
  stratification of the estimate or as a stack-level moderator. Pooling a 3-month and a
  33-month horizon into one number is no longer acceptable now that the horizon is known
  exactly.

**Focal outcome** `conflict_desa` (village-versus-village conflict), on decomposition
grounds — it carries 68% of the movement in the gate and has the flattest placebo. It is
available 2008–2024 only. `conflict_gate` is the definition-stable secondary. The focal
outcome must not be switched on the basis of which is significant in a given sample.

**Sample** Report the 22-shock and 14-shock samples side by side as **different estimands**,
not as one measured better. State the coverage rule explicitly: the restriction to
2015–2023 shocks follows from ShakeMap availability being 53.2% before 2013 and 100% from
2014, a criterion unrelated to the outcome.

**Why the counterfactual is credible.** Treated and control villages experienced the same
rupture, on the same date, in the same survey wave, in the same broad region. Every
wave-specific shock — the pandemic, national policy, questionnaire evolution, regional
economic cycles — is differenced out by construction. This is precisely the failure mode
that killed Designs A and B, and it is the only design that removes it from the estimator
rather than assuming it away.

---

## SECONDARY IDENTIFICATION DESIGN

**Continuous within-footprint dose-response (Design C inside Design D).**

Not a separate design but a separate functional form on the same variation. Report a
threshold estimate and a flexible binned estimate. Its role is to establish that the effect
tracks physical intensity monotonically rather than jumping at an arbitrary cut. Do not
impose linearity: most footprint mass sits at MMI III–V, below any damage threshold.

---

## ROBUSTNESS-ONLY DESIGNS

| design | role | constraint on its use |
|---|---|---|
| E — local spatial / narrow bandwidth | bandwidth restriction inside D (kecamatan × stack FE, distance bands) | never presented as a discontinuity; MMI contours are interpolation output, not physical breaks |
| B — horizon-aligned distributed lag | **diagnostic**, and the vehicle for the future-exposure placebo | must be reported as evidence *against* panel-wide identification, not as a result |
| C — dose alone on the panel | descriptive | `MMI = 0` conflates no-footprint with no-raster |
| PGA-derived MMI (Wald 1999) | measurement robustness | consider adding Worden et al. (2012) as a second conversion; **PGV does not exist in the pipeline — remove any PGV claim** |

---

## REJECTED DESIGNS

**A — absorbing staggered DiD.** Rejected because (i) 75% of ever-treated villages are
already treated at wave 1, leaving a small tail of usable transitions and one cohort with
37 villages; (ii) cohort assignment is mismeasured before 2013 by magnitude-selected raster
availability, so "not yet treated" partly means "shaken but unmapped"; (iii) cohort effects
flip sign by calendar wave, the signature of forcing era-specific effects into one absorbing
state; (iv) an earthquake is not an absorbing treatment.

**B — horizon-aligned episodic panel, as primary.** Rejected on evidence generated in this
audit. The horizon profile peaks at 24–36 months and is flat at 0–12, which is not a decay
shape. The peak decomposes into two wave-cells, the larger being the 2021 wave whose recall
window is the pandemic year. Most decisively, the future-exposure placebo rejects: shaking
in the 12–24 months *after* enumeration predicts conflict already reported, at
+0.0083 (p = 0.050) for the gate, +0.0108 (p = 0.007) for intergroup, and +0.0076
(p = 0.020) for `conflict_desa`, with a joint lead test at p = 0.006 for the focal outcome.
Critically, the *near* lead for the focal outcome is **negative and significant**
(`d6_f1 = −0.0087, p = 0.029`), i.e. the same sign as the claimed effect — so the
confounding runs *toward* manufacturing the result, not away from it. The failure survives
restricting to villages with no exposure in w0–w3 and survives dropping wave 2021.
Retained as a diagnostic.

**C — continuous dose as a standalone panel design.** Rejected because 36.7% of village-waves
sit at exactly MMI 0, mixing "outside every footprint" with "no ShakeMap exists", with no
coverage flag carried into the panel.

**E — local spatial comparison as primary.** Rejected because proximity is not
randomisation and the MMI VI contour is a smoothing artefact, not a physical threshold.

**F — shift-share / Bartik.** Rejected on structure. There is no predetermined share vector
allocating villages across earthquakes; seismic hazard is a single scalar already used as
the sample restriction, so the design would collapse into hazard × time.

---

## What the paper can and cannot claim

**Can claim:** among Indonesian villages that felt the same earthquake, those shaken above
the damage threshold subsequently report less village-versus-village communal conflict,
measured at a stated horizon, on a set of 14–27 identified shocks, with the effect
concentrated in the conflict type that requires cross-village mobilisation.

**Cannot claim:** the effect of earthquakes on communal conflict in Indonesia. The
panel-wide estimand is not identified in these data, and this audit produced a direct
placebo failure demonstrating it.

**Must disclose:** the 31.6% time coverage; the horizon at which each shock is observed; the
2013 coverage cliff and its magnitude selection; the shock count after tectonic dependence;
that the reported effect is below the design's own minimum detectable effect; and that the
reporting-artefact threat is narrowed but open.

**Added after referee review (see `08_referee_report.md`):**

- **The ACLED contradiction.** On the same nine shocks where PODES gives −0.0238 (p = 0.032),
  all three ACLED intervals *exclude a proportionally equivalent decline*. This must be
  disclosed, not omitted, even though the rejection rests on a proportional-equivalence
  assumption rather than a fact.
- **Wave 2021 is load-bearing here too.** OQ-004 was applied to Design B and silently waived
  for Design D. In bal14 the six shocks first observed in wave 2021 supply roughly 37% of
  treated mass, and Pidie Jaya alone supplies 49%. Stack × wave fixed effects absorb the
  common pandemic level within footprint; they do not absorb the interaction of pandemic
  restrictions and disaster aid with damage intensity.
- **The estimand is a bundle.** Villages above the damage threshold differentially receive
  BNPB and NGO aid, cash-for-work, and reconstruction. What is estimated is "damage plus the
  state's response to damage", which reverses the policy reading — it may be the aid rather
  than the earthquake that reduces conflict. This is untouched anywhere in the project.
- **bal14 still contains contemporaneous stacks.** Kawalu (horizon 0.0–4.5 months) and Poso
  (0.0–11.1) have recall windows that open *before* their own shock — the exact defect for
  which Gate 2 rejected estimand E2. Drop them or justify keeping them.
- **Villages in overlapping footprints appear in multiple stacks**, so shock-level clusters
  share units and are not independent.
