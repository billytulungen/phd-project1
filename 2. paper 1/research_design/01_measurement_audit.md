# Gate 1 — Data and Measurement Audit

**Date** 2026-08-13
**Object of audit** `4. cleandata/analysis_panel_nb2005.dta` and the pipeline that produces it
**Rule applied** Measurement before identification. Nothing here selects a specification.
All numbers are tool-computed this session or carry a `path:line` citation.

---

## Executive summary of Gate 1

Four findings change what designs are available. In order of consequence:

1. **The outcome observes 31.6% of calendar time.** The conflict question refers to a
   12-month window ending at enumeration, and PODES waves are 3–4 years apart. Between May
   2005 and May 2024, 72 of 228 months fall inside a recall window. Roughly two-thirds of
   the period in which earthquakes occur is never asked about.

2. **The horizon at which an earthquake's effect is measured varies from 0 to 36 months,
   and the variation is not controlled anywhere in the pipeline.** Median 7.6 months,
   IQR 1.1–27.9. Aceh 2004 is observed 0–4 months after the shock; Lombok 2018 is observed
   21–33 months after. Pooling them produces an average over horizons whose weights are set
   by the accident of the earthquake calendar.

3. **52.2% of MMI ≥ VI exposures are contemporaneous with the outcome window**, meaning
   part of the recall period *precedes* the shock. The variable the project calls a lag,
   `L1_D_mmi6`, is built on the calendar year before the wave year and is roughly
   two-thirds inside the outcome window. It is not a lag.

4. **The intensive margin exists in the raw data and is being discarded.** PODES records
   event counts per conflict type for 2008–2024 and casualty and damage counts for
   2002–2008. Only the 2024 counts survive cleaning. The project is running a rare binary
   outcome when a count outcome is available for six of seven waves.

Two threats that were live going in are now **closed**: the recall period is uniformly 12
months in every wave (it is not a moving target), and earthquake exposure does not predict
panel attrition or village splitting once wave composition is held fixed.

---

## A. Unit of observation

Determined from the files, not from filenames.

| Object | File | Unit | Rows |
|---|---|---|---|
| Analysis panel | `4. cleandata/analysis_panel_nb2005.dta` | village(2005 parent) × wave | 303,457 = 43,351 × 7 |
| Pre-restriction panel | `podes_panel_p2005_*` | village(2005 parent) × wave | 441,805 = 63,115 × 7 balanced |
| Raw PODES | `00. rawdata/PODES/` | village(wave-native code) × wave | 557,115 village-waves |
| Village–event shaking | `3. temp/mmi_event_native_b2005.csv` | village × earthquake | 2,485,683 (71,973 villages × 1,786 events) |
| Village–year shaking | `mmi_annual_raster_only.csv` | village × calendar year | — |
| Earthquake catalogue | `00. rawdata/Earthquake/usgs_earthquakes_indonesia.csv` | earthquake | 72,745 (1990–2024, M 3.38–9.1) |

The analysis panel is **exactly balanced**, which is imposed rather than observed: 63,115
of 80,463 ever-observed parents (78.4%) survive balancing, and the KRB Medium/High hazard
restriction then removes a further 31%, leaving 43,351. `in_sample == 1` for 100% of rows
in the analysis file, so **this file contains no outside-hazard-zone comparison group**.
Any placebo requiring low-hazard villages must be built from an earlier file.

**The analytical unit is a fixed 2005 parent village.** Later-wave child villages created
by *pemekaran* are collapsed back onto the parent, many-to-one (mean 1.118 children per
parent-wave, max 35). Conflict binaries collapse by `(max)`
(`12a_collapse_podes_p2005.do:83-89`). This cannot destroy a 1 but can manufacture one: a
parent is coded 1 if *any* child reports conflict. The share of parent-waves aggregating
more than one raw village **trends up over the panel** — 0.10% (2005), 3.85% (2008), 6.21%
(2011), 9.11% (2014), 9.36% (2018), 9.96% (2021), 9.94% (2024). Wave fixed effects absorb
the trend; they do not absorb any correlation between splitting and treatment. That
correlation was tested directly and is absent (Section E).

---

## B. Conflict outcome

### B.1 Question wording and recall period — uniform across waves

Verified against the original questionnaires, not against the pipeline's assumption.

| Wave | Field year | Gate question (verbatim) | Recall phrase |
|---|---|---|---|
| 2003 | 2002 | "Apakah pernah terjadi **konflik** di desa/kelurahan ini selama setahun terakhir" | setahun terakhir |
| 2005 | 2005 | "Apakah pernah terjadi **perkelahian massal** selama setahun terakhir" | setahun terakhir |
| 2008 | 2008 | "Apakah pernah terjadi perkelahian massal selama setahun terakhir?" | setahun terakhir |
| 2011 | 2011 | "Kejadian perkelahian massal selama setahun terakhir: Ada–1 / Tidak ada–2" | setahun terakhir |
| 2014–2024 | 2014/18/21/24 | "Kejadian perkelahian massal di desa/kelurahan selama setahun terakhir" | setahun terakhir |

**The recall window is 12 months in every wave. This threat is dead.** What changes is the
*object*: 2003 asks about "konflik" (broader), 2005 onward about "perkelahian massal" (mass
fighting). The cleaner correctly refuses to treat 2002 as comparable
(`clean_podes_0024.do:7193-7201`); the raw 2002 rate of 7.09% against 2.31% in 2005
confirms the concepts differ.

Confirmed independently in the panel data: `conflict_start` and `conflict_end` are stored
`%td` dates, constant within wave, exactly 365/366 days apart, ending 1 May of the wave year.

| wave | recall window | gap since previous wave | months of gap **not** covered |
|---|---|---|---|
| 2005 | 01may2004 → 01may2005 | — | — |
| 2008 | 01may2007 → 01may2008 | 36 | 24 |
| 2011 | 01may2010 → 01may2011 | 36 | 24 |
| 2014 | 01may2013 → 01may2014 | 36 | 24 |
| 2018 | 01may2017 → 01may2018 | 48 | 36 |
| 2021 | 01may2020 → 01may2021 | 36 | 24 |
| 2024 | 01may2023 → 01may2024 | 36 | 24 |

**Share of calendar time observed, May 2005 – May 2024: 72/228 = 31.6%.**

The 2002 field month is **UNKNOWN — REQUIRES USER INPUT**: `CLAUDE.md` asserts August, the
questionnaire prints "Juni 2002" as a code-vintage column, and no pedoman in the repository
covers 2003. This matters only if wave 2002 is ever used, which the primary panel does not.

### B.2 Response format — a break at 2008 that is not a wording break

| Wave | Gate variable | Subtype format | Consequence |
|---|---|---|---|
| 2003 | `v1703` | **single choice**, most frequent type only | subtypes undercounted |
| 2005 | `r1202a` | **single choice** `r1203a`, "paling sering" | subtypes undercounted |
| 2008 | `r1201a` | count table, 7 types | full |
| 2011 | `r1301a` | count table `r1301b1k`–`b7k` | full |
| 2014 | `r1301a` | count table `r1301b1_`–`b7_` (**underscore**) | full |
| 2018/21/24 | `r1301a` | count table `r1301b1k2`–`b7k2` | full |

Two structural consequences:

- **`conflict_desa` does not exist before 2008.** Inter-village conflict enters the
  questionnaire only in 2008. The 2003 and 2005 instruments have no such category, so
  `conflict_desa` is missing for wave 2005 by construction (confirmed in the panel: the
  2005 cell is empty). Since prior work identifies `conflict_desa` as the focal outcome on
  decomposition grounds, **the focal outcome is available for six waves, not seven.**
- **`conflict_intergroup` and `conflict_any` change definition at 2008.** In 2005 they
  equal the bare gate; from 2008 they are the communal-subtype union. This is the
  previously documented "gate wedge" and it means the anchor wave is broad while every
  later wave is narrow.

`conflict_noncom` is additionally **not comparable between 2008 and 2011+**: the 2008
definition covers only security and government-apparatus conflict, while 2011+ adds
students and "other" (`clean_podes_0024.do:10218` vs `:11824`). `conflict_gate_only` is
mechanically ≈0 from 2011 onward and should not be used.

### B.3 Missingness

No wave silently converts a missing *gate* to zero; the cleaner asserts non-empty gates.
Gate missingness is 0 in every wave except 2008 (526 obs, 0.70%), where all conflict
variables are correctly set missing.

One genuine silent conversion exists: in 2005, **69 of 1,588 gate-positive villages (4.3%)
have a blank subtype** and are coded 0 rather than missing (`clean_podes_0024.do:7801-7806`
conditions only on the gate). This depresses `conflict_warga` in the anchor wave.

### B.4 The intensive margin exists and is being thrown away

| Margin | Waves | Raw variables | Retained? |
|---|---|---|---|
| Event count per type | 2008–2024 | `r1201b*_` (2008), `r1301b*k`/`b*_`/`b*k2` | **only 2024** |
| Deaths (count) | 2002, 2005, 2008 | `v1704c1`, `r1202b1`, `r1201b*0` | no |
| Injuries (count) | 2002, 2005, 2008 | `v1704c2`, `r1202b2`, `r1201b*1` | no |
| Deaths/injuries (binary) | 2011–2024 | `r1301b*0/*1`, `r1301b*k3/k4` | no |
| Material damage (Rp) | 2002, 2005, 2008 | `v1704c3`, `r1202b3`, `r1201b*2` | no |
| Cause of brawl | 2008–2024 | `r1201b*3`, `r1301b*2`, `r1301b*k5` | no |

A harmonized **count** panel for 2008–2024 is feasible from raw data (top-coded around
8–9). A harmonized casualty-count panel is not, because the format breaks to binary at
2011. Cause codes change scheme three times (2008 → 2011 → 2014 → 2021) and only 2014+ are
bitmask-comparable, so cause is appendix material at best.

This matters for design because the current outcome is binary with a base rate of
1.3–4.1%, which is the binding constraint on power. See `04_design_feasibility.md`.

### B.5 Outcome prevalence by wave (verified)

| wave | gate | intergroup | desa | warga | suku | noncom |
|---|---|---|---|---|---|---|
| 2005 | 0.0239 | 0.0239 | — | 0.0180 | 0.0006 | — |
| 2008 | 0.0305 | 0.0270 | 0.0127 | 0.0163 | 0.0007 | 0.0016 |
| 2011 | 0.0335 | 0.0290 | 0.0144 | 0.0169 | 0.0010 | 0.0068 |
| 2014 | 0.0385 | 0.0319 | 0.0168 | 0.0182 | 0.0008 | 0.0094 |
| 2018 | 0.0414 | 0.0316 | 0.0145 | 0.0206 | 0.0006 | 0.0134 |
| **2021** | **0.0216** | 0.0172 | 0.0081 | 0.0113 | 0.0005 | 0.0062 |
| 2024 | 0.0282 | 0.0187 | 0.0089 | 0.0122 | 0.0005 | 0.0118 |

The 2021 wave measures May 2020 – May 2021 and shows a 48% drop against 2018 on the
definition-stable gate. **Wave 2021 is the COVID recall window.** Wave fixed effects absorb
the common component; they do not absorb any interaction between pandemic restrictions and
the composition of the 2021 exposure cohort. This is tracked as OQ-004 and is a scope
condition, not a bug.

---

## C. Timing reconstruction — the central Gate 1 result

### C.1 Named events against the recall calendar

For each major event: the first wave whose recall window ends after the shock, and the
horizon at which that wave's outcome observes it.

| event | date | first observing wave | alignment | months quake → window start | → window end |
|---|---|---|---|---|---|
| Aceh-Andaman | 2004-12-26 | 2005 | **inside recall** | 0.0 | 4.1 |
| Nias | 2005-03-28 | 2005 | **inside recall** | 0.0 | 1.1 |
| Yogyakarta | 2006-05-26 | 2008 | gap → next wave | 11.2 | 23.2 |
| Bengkulu | 2007-09-12 | 2008 | **inside recall** | 0.0 | 7.6 |
| Padang | 2009-09-30 | 2011 | gap → next wave | 7.0 | 19.0 |
| Mentawai | 2010-10-25 | 2011 | **inside recall** | 0.0 | 6.2 |
| Wharton Basin | 2012-04-11 | 2014 | gap → next wave | 12.6 | 24.6 |
| Pidie Jaya | 2016-12-06 | 2018 | gap → next wave | 4.8 | 16.8 |
| **Lombok** | 2018-08-05 | 2021 | gap → next wave | **20.9** | **32.9** |
| **Palu-Donggala** | 2018-09-28 | 2021 | gap → next wave | **19.1** | **31.1** |
| Ambon | 2019-09-25 | 2021 | gap → next wave | 7.2 | 19.2 |
| Sulbar | 2021-01-14 | 2021 | **inside recall** | 0.0 | 3.5 |
| Cianjur | 2022-11-21 | 2024 | gap → next wave | 5.3 | 17.3 |
| Tanimbar | 2023-01-09 | 2024 | gap → next wave | 3.7 | 15.7 |

Only 43.5% of the 168 M ≥ 6.5 events between May 2003 and May 2024 fall inside any recall
window at all.

### C.2 Horizon distribution at the village-event level

21,592 village-event exposures at MMI ≥ VI, from 203 events across 15,693 villages.
Horizon = months from the shock to the end of the first recall window that ends after it.

| horizon band | village-events |
|---|---|
| 0–6 mo | 10,272 |
| 6–12 mo | 1,006 |
| 12–18 mo | 2,048 |
| 18–24 mo | 2,154 |
| 24–30 mo | 1,181 |
| 30–36 mo | 1,270 |
| 36–48 mo | 18 |

**Median 7.6 months, IQR 1.1–27.9, range 0.2–36.** 52.2% of exposures are contemporaneous
— the shock falls inside the window the outcome asks about, so part of the recall period
precedes treatment.

By observing wave:

| wave | village-events | events | villages | median horizon | share contemporaneous |
|---|---|---|---|---|---|
| 2005 | 13,782 | 75 | 12,008 | 1.1 | 71.9% |
| 2008 | 1,614 | 27 | 1,516 | 7.6 | 63.2% |
| 2011 | 2,368 | 23 | 2,321 | 19.0 | 7.2% |
| 2014 | 829 | 18 | 810 | 24.6 | 6.8% |
| 2018 | 1,311 | 18 | 1,307 | 16.8 | 4.0% |
| 2021 | 1,090 | 26 | 962 | 31.1 | 1.7% |
| 2024 | 595 | 15 | 563 | 17.3 | 7.9% |

Wave 2005 carries 64% of all exposure mass and is almost entirely contemporaneous; waves
2011–2024 are almost entirely lagged, at horizons of 17–31 months. **The panel's early and
late exposure are measured at completely different points in event time.** Any pooled
estimator that ignores this is averaging incomparable quantities.

### C.3 The pipeline's "lag" is not a lag

`L1_mmi_mean` and `L1_D_mmi6` are merged on `year = field_year − 1`, i.e. the calendar year
preceding the wave year (`12b_merge_mmi_p2005.do:153-157`, label *"max in (field_year-1)"*).

For wave 2005: `L1` covers calendar 2004; the recall window is May 2004 – May 2005.
**Eight of the twelve `L1` months fall inside the outcome window; four precede it.** The
same 8/12 overlap holds in every wave. The count confirms it — `L1_D_mmi6` flags 2,695
in-sample villages in wave 2005, which is the 26 December 2004 Aceh event, an event inside
the recall window.

The declared main equation in `CLAUDE.md` ("always lag by one period") therefore does not
estimate a lagged effect. This is **OQ-002**, now resolved as a confirmed defect.

### C.4 Exposure by 12-month band relative to enumeration

This is the object the design should be built on. Band *k* = shock in `(E−12(k+1), E−12k]`
where *E* is the enumeration date. Villages at MMI ≥ VI:

| band | 2005 | 2008 | 2011 | 2014 | 2018 | 2021 | 2024 | total |
|---|---|---|---|---|---|---|---|---|
| lead +12 to +24 mo (future) | 508 | 1,804 | 52 | 122 | 135 | 464 | 0 | 3,085 |
| lead 0 to +12 mo (future) | 34 | 376 | 720 | 17 | 815 | 78 | 3 | 2,043 |
| **k=0** (inside recall window) | 9,179 | 976 | 141 | 48 | 53 | 14 | 38 | 10,449 |
| **k=1** (12–24 mo before) | 53 | 508 | 1,804 | 52 | 1,117 | 135 | 464 | 4,133 |
| **k=2** (24–36 mo before) | 160 | 34 | 376 | 720 | 122 | 815 | 78 | 2,305 |

Three things follow.

- **k=0 is unusable as a causal band**: 88% of it is the single wave-2005 Aceh event, and
  by construction part of the recall period precedes the shock.
- **k=1 is the best-populated clean band**: 4,133 villages, 44 events, spread across all
  seven waves. Its province composition is genuinely diverse — Aceh 33.7%, Sumbar 26.1%,
  Sumut 11.2%, Riau 6.7%, Jabar 5.7%, Maluku 4.7%, DIY 4.5%, Jateng 3.2%. Its large events
  are Yogyakarta 2006 (323 villages), Padang 2009 (1,436), Sinabang 2010 (253), Pidie Jaya
  2016 (1,109), Cianjur 2022 (151), Tanimbar 2023 (126), Sibolga 2022 (116) — the major
  populated-land earthquakes of the period, at a homogeneous 5–19 month horizon, and
  **without leaning on Aceh 2004**.
- **A genuine placebo exists and is well powered**: 3,085 + 2,043 villages experience
  MMI ≥ VI *after* the enumeration date. Future shaking cannot affect conflict already
  reported in a closed window, so a non-zero lead coefficient is direct evidence of
  confounding. This test is feasible today and appears not to have been run.

The same event is observable at several horizons in successive waves (Aceh 2004 appears at
k=0 in wave 2005 and again at k=3 in wave 2008). Because the phase of an earthquake
relative to the May enumeration cycle is set by tectonics and not by village
characteristics, **that phase is a plausibly exogenous source of variation in the horizon
at which the outcome is measured.** That is the raw material for a defensible event-time
design, and it is currently unused.

---

## D. Geographic harmonization

**Method.** `id_parent_2005` is built by chaining BPS Master File Desa lineage files
(1998–2024) into `chain_crosswalk_to_2005.csv`, with fuzzy name recovery
(`token_sort_ratio`, threshold 0.92) as a fallback tier. Anchor methods:
`direct_mfd` 81.49%, `self_2005` 13.41%, `infer_unique_child` 2.68%, `self_2005_podes`
1.19%, `fallback_2003` 1.24%.

**Match rates — three distinct numbers that must not be conflated.**

| stage | measure | value |
|---|---|---|
| Crosswalk coverage | raw village-waves mapped | 544,873 / 557,115 = **97.80%** |
| Panel balance | parents present in all 7 waves | 63,115 / 80,463 = **78.4%** |
| Geometry coverage | PODES-2005 villages with a polygon | 65,794 / 68,637 = **95.9%** |

Unmatched raw villages **become their own parent** rather than being dropped
(`12a_collapse_podes_p2005.do:69`); 12,242 rows (2.20%) take this route. The related open
defect — 1,071 desa re-anchored away from their own 2005 identity — remains open.

Per-wave unmatched shares: 2005 4.11% (the anchor wave is the worst), 2008 2.66%, 2011
0.83%, 2014 1.33%, 2018 1.43%, 2021 2.52%, 2024 2.79%.

**Boundary geometry.** Polygons are the BPS 2014 shapefile dissolved onto `id_parent_2005`,
with layered fill. The *same* geometry is used for every wave, and MMI is joined once to
those fixed polygons. This is the right choice for this design: because children are
exhaustively collapsed into parents, boundary reassignment between waves cannot shift a
polygon, so harmonization cannot mechanically move treatment. Residual error is the 2014
vintage mismeasuring true 2005 extents. Quantifying it would need a contemporaneous 2005
map, which does not exist in the repository — **UNKNOWN — REQUIRES USER INPUT**.

---

## E. Does treatment affect measurement?

This was the highest-priority threat going in. It was tested directly and the mechanical
version is **closed**.

**Attrition.** Balance rate: ever-exposed 87.28% (N=15,587) vs never-exposed within the
same geometry universe 89.05% (N=55,171). The raw next-wave exit gap (2.11% vs 0.97%) is
**wave composition**, not treatment: 12,008 of 15,690 first exposures sit in the
2005 → 2008 transition, which had the highest attrition for everyone.

Wave-matched, exposure → missing at the next wave:

| t | exposed | unexposed | diff | p |
|---|---|---|---|---|
| 2005 | 2.53% | 2.63% | −0.11 pp | 0.52 |
| 2008 | 1.30% | 0.78% | **+0.53 pp** | **0.025** |
| 2011 | 0.45% | 0.71% | −0.26 pp | 0.15 |
| 2014 | 1.00% | 1.27% | −0.27 pp | 0.49 |
| 2018 | 0.00% | 0.67% | **−0.67 pp** | **0.004** |
| 2021 | 0.00% | 0.07% | −0.07 pp | 0.42 |

**Wave-stratified pooled difference: −0.12 pp.** One positive cell (2008), one negative
(2018). Exposure does not predict disappearing from the panel.

**Village splitting.** Exposure between *t* and *t+1* → increase in children mapped to the
parent: exposed mean Δn = 0.0265 (2.19% increase) vs unexposed 0.0270 (2.35%),
Welch t = −0.18. **No evidence that shaking causes pemekaran.**

**Item non-response.** The conflict gate is missing *less* after exposure (0.04% vs 0.10%,
wave-stratified −0.018 pp). Enumeration quality does not deteriorate above the damage
threshold.

**One genuine treatment-correlated measurement gap.** `police` is missing for 2.66% of
exposed village-waves and 0.00% of unexposed. All 485 cases are West Sumatra in 2011: the
*nagari* questionnaire uses a different layout, and that layout gap coincides with the
Padang 2009 footprint. The conflict gate itself is unaffected, but **any 2011 specification
whose controls drop those rows differentially trims the treated group in the most-exposed
province of that wave.**

**What remains open.** The mechanical reporting artifact is ruled out. The *behavioural*
version — that a village head in a damaged village reports fewer brawls for reasons other
than fewer brawls occurring — is not, and cannot be settled with PODES alone. This is
**OQ-006**, and it remains the most serious unresolved threat in the project.

---

## Gate 1 stop condition

The stop condition was: do not recommend an estimator until outcome timing and exposure
timing are understood. That condition is now met. The binding facts carried into Gate 2:

- outcome = 12-month window ending 1 May, uniform across waves, observing 31.6% of time;
- exposure horizon ranges 0–36 months and is currently uncontrolled;
- the pipeline's "lag" is two-thirds contemporaneous;
- `conflict_desa`, the outcome with the strongest decomposition case, exists only 2008–2024;
- a well-powered future-exposure placebo is available and unused;
- treatment does not affect panel membership, splitting, or gate response.
