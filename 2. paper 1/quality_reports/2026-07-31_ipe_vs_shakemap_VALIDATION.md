# Can an IPE substitute for ShakeMap? Validation report

Date: 2026-07-31
Scripts: `1. dofiles/diagnostics/zz_ipe_validation_p2005.py`, `zz_ipe_validation2_p2005.py`
Logs: `2. log/zz_ipe_validation_p2005.log`, `zz_ipe_validation2_p2005.log`
Tables: `5. output/tables/ipe_coefficients.csv`, `ipe_validation_metrics.csv`,
`ipe_villageyear_confusion.csv`, `ipe_round2_summary.csv`

## Why this was run

USGS publishes a ShakeMap for only 53.2% of M>=5.5 Indonesian events before 2013
and for 100% from 2013 on. Every MMI variant in this project is a transform of
the same ShakeMap raster, so the gap cannot be closed from inside the current
data. An Intensity Prediction Equation predicts MMI from magnitude, depth and
distance, which the catalogue carries for 100% of 59,976 events. The question is
whether such a prediction is accurate enough to serve as exposure.

## Design

The functional form is the Allen/Wald-type saturation model

    MMI = c0 + c1*M + c2*ln(sqrt(R^2 + (1 + c3*exp(M-5))^2)) + c4*R

with R the hypocentral distance from the event to the village representative
point. Coefficients are **estimated on this project's own ShakeMap output**, not
taken from a published table, so every number traces to a run here and the model
is calibrated to Indonesian subduction geometry and to the exact mean-then-max
village aggregation used downstream.

Fitting on ShakeMap and then validating against ShakeMap would be circular, so
the 1,423 events are split 70/30 **by event** (seed 42): 996 training events
(1,311,733 village-event rows), 427 held-out events (471,919 rows). Every metric
below is out-of-sample.

## Result 1: the IPE is accurate in the body of the distribution

Held-out village-event level:

| | |
|---|---|
| bias | −0.054 MMI |
| MAE | 0.293 |
| RMSE | 0.390 |
| R² | 0.805 |
| within 0.5 MMI | 86.2% |
| within 1.0 MMI | 98.5% |

And, importantly for the intended use, **the accuracy does not depend on the
era**: MAE 0.299 for 2000–2012 versus 0.288 for 2013–2024. Whatever the model
can do, it does equally well inside the pre-2013 gap.

## Result 2: it fails precisely where the treatment lives

Bias by ShakeMap intensity band, held-out:

| ShakeMap MMI | n | bias | MAE |
|---|---|---|---|
| < 4 | 408,039 | −0.027 | 0.282 |
| 4–5 | 51,745 | −0.116 | 0.277 |
| 5–6 | 9,602 | −0.559 | 0.564 |
| **6–7 (treated band)** | **2,101** | **−1.138** | **1.138** |
| >= 7 | 432 | −2.141 | 2.141 |

The error is not noise, it is systematic under-prediction that grows with
intensity. Translated into the variable the paper actually uses, village-year
`D_mmi6` reconstructed from held-out events:

| | ShakeMap treated | IPE treated | sensitivity | precision |
|---|---|---|---|---|
| D_mmi5 | 11,917 | 5,405 | 42.5% | 93.7% |
| **D_mmi6 (primary)** | **2,521** | **48** | **1.9%** | 97.9% |
| D_mmi7 | 432 | 0 | 0.0% | — |

The first fit recovers 47 of 2,521 treated village-years.

## Result 3: this is not an artefact of the fitting choice

88% of the rows sit below MMI 4, so an unweighted fit optimises the far field.
Round 2 refitted five ways and then established a model-free ceiling.

| Specification | MAE | bias at MMI>=6 | D_mmi6 sensitivity | precision |
|---|---|---|---|---|
| A1 all rows, unweighted | 0.293 | −1.31 | 1.9% | 97.9% |
| A2 R <= 250 km | 0.292 | −1.31 | 0.7% | 100.0% |
| **A3 weighted by exp(MMI)** | 0.361 | −0.57 | **44.5%** | **51.6%** |
| A4 ShakeMap MMI >= 4 only | 0.558 | −1.26 | 4.0% | 98.1% |
| A5 MMI >= 4, saturation bounded >= 0 | 0.548 | −1.26 | 1.3% | 100.0% |

Weighting buys sensitivity by destroying precision: A3 flags roughly twice as
many village-years as are truly treated, so about half of its treatment
assignments are wrong.

**A benchmark, NOT a ceiling** (corrected 2026-07-31 after adversarial
re-verification, `2026-07-31_fable2b_reverification_REPORT.md`). This block
originally called the non-parametric lookup a "model-free ceiling" on what any
point-source predictor could achieve. That was overstated: a logistic in
M, M², ln R, M·ln R and depth beats it, reaching **68.7% sensitivity at 37.5%
precision**, and 62.9% at 45.8%. The lookup below is therefore a benchmark, not
a bound. The operative conclusion is unchanged, because no operating point of
either model avoids roughly 50% false flags or roughly 35% missed treatments.

Replacing the parametric model with a non-parametric lookup,
the empirical P(MMI >= VI | magnitude bin, distance bin) estimated on training
events and applied to held-out events, gives the best any point-source predictor
can do with this information:

| probability cut-off | village-years flagged | sensitivity | precision |
|---|---|---|---|
| 0.1 | 4,342 | 64.0% | 37.1% |
| 0.2 | 2,252 | 28.5% | 31.9% |
| 0.3 | 1,418 | 23.8% | 42.4% |
| 0.5 | 1,124 | 23.3% | 52.2% |

At best, 64% of true treatments recovered while 63% of the flagged village-years
are false positives, and the richer logistic noted above only pushes that to
68.7% at 37.5%. There is no operating point that is simultaneously accurate
enough to define treatment.

## Result 4: why, and how much of it is irreducible

Decomposing the held-out residual: **64.3% of the residual variance is a
per-event offset** (sd 0.369 MMI, p05 −0.43, p95 +0.59), not within-event
scatter. That offset is rupture geometry, directivity, depth error and regional
site response, exactly what ShakeMap adds over magnitude and distance and
exactly what a catalogue-only predictor cannot know.

Granting the model an oracle that knows each event's offset cuts MAE from 0.293
to 0.133, yet `D_mmi6` sensitivity only reaches 9.3%. Even knowing the event's
average level, the near-field decay shape is still wrong. MMI >= VI is a
small-area, near-field phenomenon: only 2,533 of 471,919 held-out village-events
(0.54%) reach it.

## Verdict

**The IPE cannot replace ShakeMap for the primary treatment.** It should not be
used to fill the pre-2013 gap in `D_mmi6`, and no reweighting or refitting
rescues it, because the limitation is informational rather than functional.

What it *can* legitimately support:

1. **A continuous-exposure robustness check.** Unbiased with MAE 0.29 and R²
   0.81, era-invariant. A specification using IPE-predicted continuous MMI would
   not be a good treatment variable but would be a defensible robustness column
   where measurement error is at least constant across waves.
2. **Screening the size of the gap.** Applying the model to the 587 missing
   M>=5.5 pre-2013 events would bound how many village-years plausibly crossed
   MMI >= VI without a ShakeMap. Given ~50% precision the answer is a range, not
   a count, but an upper bound is still informative for the disclosure paragraph.

---

# Addendum: how big is the pre-2013 gap, actually?

Script: `1. dofiles/diagnostics/zz_ipe_gap_pre2013_p2005.py`
Log: `2. log/zz_ipe_gap_pre2013_p2005.log`
Tables: `5. output/tables/ipe_gap_pre2013_summary.csv`, `ipe_gap_pre2013_by_year.csv`

The validation says the IPE cannot say *which* village-year crossed MMI >= VI.
It can still say *how many*, because a calibrated probability model gives an
unbiased expected count even when no individual assignment is reliable. That is
the question the disclosure paragraph needs.

## Method

Two estimators of P(MMI >= VI | M, depth, R), to bracket functional-form risk:
non-parametric 2-D bins in (magnitude, log distance), and a logistic regression
in M, ln R, depth and interactions. Both fitted on training events only, then
**calibration-tested on held-out events**: does sum(P) reproduce the observed
number of MMI >= VI village-events?

| estimator | actual | expected | ratio |
|---|---|---|---|
| bins | 2,533 | 1,215 | 0.48 |
| logistic | 2,533 | 1,771 | 0.70 |

Both **under-predict**, the bins badly. The logistic is monotone but low
throughout its range (predicted 0.106 where the actual rate is 0.156; 0.315 vs
0.411; 0.688 vs 0.782). Every count below is therefore reported both raw and
divided by its calibration ratio, and the corrected logistic figure is the one
to lean on.

Screening bounds are empirical, from the observed ShakeMap data: the smallest
magnitude that ever produced a village MMI >= VI is **M4.9**, and the largest
distance at which it ever occurred is **453 km**. The screen applied is
M >= 4.6 within 680 km, comfortably outside both.

## What is missing

**10,234** pre-2013 events above the screen have no ShakeMap. But the size
distribution is the whole story:

| | events |
|---|---|
| M >= 4.6 | 10,234 |
| M >= 5.5 | 587 |
| M >= 6.5 | **19** |
| M >= 7.0 | **4** |

The events USGS did not map are overwhelmingly moderate. The large shallow
events that actually generate MMI >= VI over inhabited area almost all have a
ShakeMap.

## Expected extra MMI >= VI village-years, 2000–2012

| | bins | logistic |
|---|---|---|
| all villages, raw | 30 | 152 |
| all villages, calibration-corrected | 63 | **218** |
| in_sample == 1, raw | 28 | 134 |
| in_sample == 1, corrected | 57 | **191** |

Against **8,827** MMI >= VI village-years actually observed from ShakeMap in the
same period.

## What the panel actually consumes

The primary treatment `L1_D_mmi6` lags to 2004, 2007 and 2010 for waves 2005,
2008 and 2011. Wave 2014 lags to 2013, which has complete coverage.

| | bins | logistic |
|---|---|---|
| L1 lag years (2004/2007/2010), in_sample, raw | 9 | 61 |
| L1 lag years, in_sample, **corrected** | **18** | **87** |
| windowed years (2006/07/09/10/12), in_sample, corrected | 13 | 55 |

**Benchmark: the panel currently records 1,824 treated village-waves**
(`L1_D_mmi6==1 & in_sample==1`) across all seven waves.

## Reading

**CORRECTED 2026-07-31** after adversarial re-verification
(`2026-07-31_fable2b_reverification_REPORT.md`). This section originally read
"18 to 87 additional treated village-waves, roughly 1% to 5%". That upper end is
understated, because the single global calibration ratio hides very
heterogeneous calibration across the magnitude range: roughly 0.64 at M5.5–6,
**2.2–2.8 over-prediction at M6–7**, 0.48 at M7+, and effectively unidentified
below M5.5, which is where 9,647 of the 10,234 missing events sit. Correcting
per bin instead of globally gives about **139** extra L1 in-sample village-waves
rather than 87.

The defensible statement is therefore a range of roughly **9 to 139 additional
treated village-waves, that is 0.5% to 7.6%** of the 1,824 treated. Do not quote
"1–5%" as a bound. By year the largest single contribution is 2004 (the Aceh
year, where the M9.1 event itself is mapped but many aftershocks are not).

So the gap is large in *event count* and small in *treatment consequence*. The
direction is the expected one: some genuinely treated villages are coded as
controls, which attenuates the estimate toward zero. At 1–5% of treatments the
implied attenuation is minor, and the sign of the bias works against finding an
effect, not for it. That is the honest sentence for the data section.

Two things this does **not** license. It is an expected count, not a set of
identified village-years, so it cannot be used to patch the treatment variable.
And the calibration correction is a single global ratio, not a per-cell
adjustment, so the corrected figures are order-of-magnitude, not precise.

## Caveats on this test

- The IPE is fitted here rather than taken from the literature. A published
  subduction-specific IPE using **rupture** distance could do better, but rupture
  geometry is not in the catalogue, so it is not available for the missing
  events either. The non-parametric ceiling in Result 3 bounds any predictor
  restricted to magnitude, depth and epicentral distance.
- The fit is conditional on the village falling inside a ShakeMap footprint, so
  it is truncated: per-event minimum ShakeMap MMI has median 2.87, and the
  maximum village distance covered has median 234 km. Beyond the footprint the
  model extrapolates below the footprint floor, far under the VI threshold.
- Village position is the polygon representative point, so intra-village
  variation in shaking is ignored, as it is in the ShakeMap zonal mean.
