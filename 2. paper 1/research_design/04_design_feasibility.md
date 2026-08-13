# Gate 4 — Feasibility, Support, and Power

**Date** 2026-08-13

The question this gate answers: can the data support the design Gate 3 selected? The
governing distinction is between **many village observations** and **many independent
identifying shocks**. This project has an enormous amount of the first and very little of
the second.

---

## 1. Panel dimensions

| quantity | value |
|---|---|
| Village-wave observations (analysis panel) | 303,457 |
| Villages | 43,351 |
| Waves | 7 (2005, 2008, 2011, 2014, 2018, 2021, 2024) |
| Balanced | yes, by construction |
| Villages before KRB restriction | 63,115 |
| Parents ever observed | 80,463 |
| Raw village-waves before collapse | 557,115 |

The sample is the intersection of three filters: crosswalk coverage (97.80%), panel balance
(78.4% of parents), and the KRB Medium/High hazard restriction (68.7% of balanced parents).

---

## 2. Treatment counts

Village-waves flagged, on the primary panel:

| treatment variable | definition | count |
|---|---|---|
| `d6_w0` | MMI ≥ VI inside the recall window | 8,762 |
| `d6_w1` | MMI ≥ VI 12–24 months before enumeration | 3,667 |
| `d6_w2` | MMI ≥ VI 24–36 months before | 2,098 |
| `d6_w3` | MMI ≥ VI 36–48 months before | 8,712 |
| `L1_D_mmi6` | MMI ≥ VI in calendar year before wave year | 4,048 |
| `D_exposure_interval` | any MMI ≥ VI in the inter-wave interval | 5,188 |

Villages ever crossing MMI ≥ VI (any event 1990–2024): **13,064 of 43,351 = 30.1%**.
Ever ≥ VII: 5,039.

**Cohort structure** (first-exposure, in-sample):

| cohort | wave | villages |
|---|---|---|
| g2 | 2005 | **9,856** |
| g3 | 2008 | 880 |
| g4 | 2011 | 1,145 |
| g5 | 2014 | **37** |
| g6 | 2018 | 203 |
| g7 | 2021 | 721 |
| g8 | 2024 | 221 |
| never | — | 30,287 |

**75% of ever-treated villages are already treated at wave 1.** Cohort g5 has 37 villages.
Under the alternative `D_exposure_interval` coding the cohorts are different again
(1,149 / 1,607 / 544 / 1,190 / 94 / 309), which is the inconsistency logged as OQ-003.
Repeat exposure is essentially absent under that coding: 4,598 villages exposed once,
**295 twice**, none more.

---

## 3. Shock counts — the number that actually matters

| definition | count |
|---|---|
| Catalogue events, 1990–2024, M ≥ 4 | 72,745 |
| ShakeMap rasters on disk | 2,102 |
| Events whose footprint touches ≥ 1 village | 1,786 |
| Events producing MMI ≥ VI in-sample | **171** |
| Events with ≥ 100 footprint villages **and** ≥ 10 in-sample villages at MMI ≥ VI | 28 |
| After merging physically dependent events | **27 shocks** |
| unbal22 working sample | 22 |
| bal14 working sample | **14** |

**The identifying variation is 14 to 27 shocks, not 303,457 observations.** Every inference
statement must be built on that number.

Concentration is extreme. Village-event exposures at MMI ≥ VI, May 2004 – May 2024, by
province: Aceh 42.5%, North Sumatra 27.9%, West Sumatra 6.7%, Central Sulawesi 4.0%,
Bengkulu 3.0%, NTB 2.5%. **Aceh and North Sumatra together are 70.4%**, and they are
largely one tectonic sequence — the 2004–2012 Sunda megathrust rupture and its aftershocks.
Dropping Aceh entirely leaves the published headline essentially unchanged
(−0.0196 against −0.0202), so this is a statement about *independent information*, not
about an Aceh-specific confounder.

**OQ-005 stands**: the effective number of independent shocks is smaller than 27, because
Bengkulu 2007, Bukittinggi 2007, Padang 2009, Aceh Bireun 2013, and Pidie Jaya 2016 sit on
the same fault system. A defensible paper must state a shock count after an explicit
tectonic-dependence rule, not just after a 7-day/50%-overlap merge.

---

## 4. Horizon feasibility for the primary design

Each within-event stack's rel = 0 outcome is measured at a horizon fixed by the shock's
date relative to the May enumeration cycle. Computed this session:

| shock | date | M | first obs wave | horizon (months, start–end) | villages MMI ≥ VI |
|---|---|---|---|---|---|
| SE Sulawesi | 2011-04-24 | 6.1 | 2011 | 0.0–0.2 | 29 |
| Manokwari | 2008-01-07 | 5.9 | 2008 | 0.0–3.8 | 44 |
| Kawalu | 2017-12-15 | 6.5 | 2018 | 0.0–4.5 | 31 |
| Sumbawa | 2007-11-25 | 6.5 | 2008 | 0.0–5.2 | 12 |
| Bengkulu (merged) | 2007-09-12 | 8.4 | 2008 | 0.0–7.6 | 349 |
| Aceh Bireun | 2013-07-02 | 6.1 | 2014 | 0.0–10.0 | 44 |
| Poso | 2017-05-29 | 6.6 | 2018 | 0.0–11.1 | 14 |
| Bukittinggi | 2007-03-06 | 6.4 | 2008 | 1.8–13.9 | 157 |
| Tanimbar | 2023-01-09 | 7.6 | 2024 | 3.7–15.7 | 44 |
| **Pidie Jaya** | 2016-12-06 | 6.5 | 2018 | 4.8–16.8 | **1,092** |
| Cianjur | 2022-11-21 | 5.6 | 2024 | 5.3–17.3 | 149 |
| **Padang** | 2009-09-30 | 7.6 | 2011 | 7.0–19.0 | **1,224** |
| Ambon | 2019-09-25 | 6.5 | 2021 | 7.2–19.2 | 56 |
| Tasikmalaya | 2009-09-02 | 7.0 | 2011 | 7.9–19.9 | 85 |
| Palu S. | 2012-08-18 | 6.3 | 2014 | 8.4–20.4 | 20 |
| Halmahera | 2019-07-14 | 7.2 | 2021 | 9.6–21.6 | 17 |
| Yogyakarta | 2006-05-26 | 6.3 | 2008 | 11.2–23.2 | 314 |
| Sulawesi | 2019-04-12 | 6.8 | 2021 | 12.6–24.6 | 12 |
| Talaud | 2009-02-11 | 7.2 | 2011 | 14.6–26.6 | 63 |
| Manokwari | 2009-01-03 | 7.4 | 2011 | 15.9–27.9 | 41 |
| Timor | 2021-12-29 | 7.3 | 2024 | 16.0–28.1 | 33 |
| Gorontalo | 2008-11-16 | 7.4 | 2011 | 17.4–29.4 | 174 |
| **Palu** | 2018-09-28 | 7.5 | 2021 | 19.1–31.1 | **373** |
| Sorong | 2015-09-24 | 6.6 | 2018 | 19.2–31.2 | 22 |
| Lombok E | 2018-08-25 | 5.5 | 2021 | 20.2–32.2 | 16 |
| **Lombok** | 2018-08-05 | 6.9 | 2021 | 20.9–32.9 | **358** |
| Papua | 2015-07-27 | 7.0 | 2018 | 21.2–33.1 | 28 |

Median horizon-end 19.9 months; range 0.2 to 33.1.

**Two things follow.**

1. **The within-event design inherits the horizon problem.** Pooling all stacks averages an
   effect measured 3 months after Manokwari with one measured 33 months after Lombok. The
   horizon is constant *within* stack but varies enormously *across* stacks. This is
   fixable — horizon is observed exactly — and fixing it is the highest-value next analysis.
2. **The mass is better placed than the median suggests.** The two largest stacks, Padang
   (1,224) and Pidie Jaya (1,092), are both measured at roughly 5–19 months and together
   supply about half the treated mass. Palu and Lombok (731 combined) sit at 19–33 months,
   in the COVID window. A horizon-restricted primary specification is therefore feasible
   without discarding most of the data.
3. **bal14 is the long-horizon subsample.** Its 14 shocks have horizon-ends of 4.5 to 33.1
   months, median ≈ 21. It is better identified (all 2015–2023, zero pre-2013 coverage
   problems) but it is *not* the same estimand as the 22-shock sample, and it leans on the
   pandemic wave.

---

## 5. Outcome prevalence and power

Base rates on the analysis panel: `conflict_gate` 0.0311, `conflict_intergroup` 0.0256,
`conflict_warga` 0.0162, `conflict_desa` 0.0126, `conflict_noncom` 0.0082,
`conflict_suku` 0.0007.

Within the within-event design, treated villages' own pre-period bases are higher —
gate 0.0578, intergroup 0.0521, `conflict_desa` 0.0281 — and these are the correct
denominators for scaling effects. Using the pooled base instead turns a −48% effect into a
spurious −82%.

**Minimum detectable effect.** With 14 shock clusters and the observed clustered standard
error for `conflict_desa` in the binary DiD form (0.0056), the MDE at 80% power and 5% size
is approximately 2.8 × 0.0056 = **0.0157**, which is **56% of the treated pre-period base
of 0.0281**. The estimated effect is −0.0123, i.e. 44% of base — **below the study's own
minimum detectable effect**.

That is the single most important power statement in this document. The design is not
powered to detect the effect it reports. This does not mean the estimate is wrong; it means
a null on any subsample carries little information, and the significant results that do
appear should be read as compatible with a range of true effects that includes both zero
and effects twice the size reported.

`conflict_suku` at a base of 0.0007 and `conflict_gate_only` at 0.00023 are not usable
outcomes at any sample size available here.

**The unused intensive margin is the most direct route to more power.** Event counts per
conflict type exist in the raw questionnaires for 2008–2024 and are currently discarded
(only 2024 survives cleaning). A count or ordered outcome over six waves would raise power
without changing the identification strategy.

---

## 6. Common support and overlap

Within-footprint MMI spread is ample: p25–p95 of 3.49–7.20 for Aceh 2004 (sd 1.53),
4.49–7.74 for Nias 2005 (1.48), 3.94–7.09 for Padang 2009 (1.10), 3.54–7.34 for Pidie Jaya
2016 (1.36). There is genuine intensity variation inside every large footprint.

The caution is where the mass sits: across all in-sample village-events, 51.7% of rows are
MMI [3,4) and only 1.09% are ≥ VI. Within a footprint, the centred dose is therefore
dominated by variation *below* any damage threshold. A linear dose specification is
identified mostly off a range where no physical damage occurs. Threshold and binned
specifications must be reported alongside.

For the panel designs, prior overlap diagnostics found common support clean overall but the
control-group **effective sample size for cohort g5 at 3.5% of nominal and g7 at 41%** —
and g7 is the cohort the published paper cites as its largest ATT.

---

## 7. Data-quality constraints that bind on feasibility

| constraint | magnitude | binds on |
|---|---|---|
| ShakeMap availability pre-2013 | 53.2%, magnitude-selected (48.4% → 93.2%) | every design using untreated status before 2013 |
| 2013 transition | 93.0% in 2013, 100% from 2014 | the "post-2013 only" restriction is defensible and should be stated as a coverage rule, not a robustness choice |
| `MMI = 0` conflates no-footprint with no-raster | 36.7% of village-waves at exactly 0; no coverage flag in the panel | dose-response, control-group purity |
| `D_exposure_interval` defect | drops 21.6% of true interval exposure, including 94% of Palu + Lombok | every episodic/dCdH result built on it |
| `conflict_desa` starts 2008 | 6 of 7 waves | the focal outcome |
| Windowed-exposure merge | 6.0% of panel rows unmatched and zero-filled | all `d6_w*` specifications |

---

## Verdict

The within-earthquake design is **feasible but tight**. It has enough within-footprint
intensity variation, enough villages, and a defensible coverage rule. What it does not have
is enough independent shocks to be well powered, and it currently averages across a
0–33 month horizon range that the data allow it to condition on.

The binding constraints, in order: (1) 14–27 shocks, fewer once tectonic dependence is
respected; (2) an effect smaller than the design's own MDE; (3) an uncontrolled horizon
mixture that is fixable today; (4) a binary outcome when a count outcome exists in the raw
data.
