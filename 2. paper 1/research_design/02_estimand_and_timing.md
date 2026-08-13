# Gate 2 — Causal Estimand and Timing

**Date** 2026-08-13
**Depends on** `01_measurement_audit.md`

The Gate 1 facts that constrain every estimand below:

- outcome = mass-brawl indicator over `(1 May t−1, 1 May t]`, uniform across waves;
- 31.6% of calendar months are inside a recall window;
- exposure horizon ranges 0–36 months, median 7.6, IQR 1.1–27.9;
- 52.2% of MMI ≥ VI exposures are contemporaneous with the outcome window;
- pre-2013 ShakeMap availability is 53.2% and **selected on magnitude** (48.4% at
  M5.5–5.9 rising to 93.2% at M7.0+), so "not exposed" before 2013 partly means
  "shaken but unmapped", and the unmapped events are disproportionately the moderate ones.

---

## The left-censoring problem is severe, not marginal

**First observed exposure is not first true exposure**, and here the gap is not a
technicality. Of 13,064 in-sample villages that ever cross MMI ≥ VI, **9,856 (75%) are
already treated at wave 1 (2005)**. The remaining cohorts are g3 = 880, g4 = 1,145,
g5 = 37, g6 = 203, g7 = 721, g8 = 221.

Three consequences:

1. A first-exposure design has only about 3,200 villages with a usable treatment
   transition, of which cohort g5 has **37 villages**. Prior overlap diagnostics found the
   effective sample size of the g5 control group to be 3.5% of nominal.
2. The 2005 "always-treated" block cannot serve as a treatment contrast at all, so it
   silently becomes part of the comparison structure rather than the treatment.
3. The exposure history is censored at 1990 by data availability and at 2005 by the panel.
   Villages on the Sunda megathrust have been shaken repeatedly for centuries. Coding a
   2016 shock as a village's "first" damaging earthquake is a statement about the ShakeMap
   archive, not about the village.

**Multiple earthquakes inside one reference period** also prevent clean attribution: the
Bengkulu 2007 M8.4 and its M7.9 aftershock are one physical shock catalogued as two, and
the 2018 Lombok sequence contains at least two qualifying events. Any design at the
event level must merge physically dependent events before clustering.

---

## Candidate estimands

### E1 — Effect of first damaging exposure (absorbing staggered)

| | |
|---|---|
| Treatment | `D_treat = 1` from the first wave whose enumeration follows a MMI ≥ VI event |
| Outcome | conflict in `(E−12, E]` |
| Unit | village × wave |
| Timing | absorbing, never switches off |
| Comparison | never-treated + not-yet-treated villages |
| Interpretation | effect of having ever been damaged, averaged over all elapsed times |
| Assumptions | parallel trends across seismic zones; no anticipation; correct cohort assignment |

**Verdict: unsuitable.** Four independent failures. (i) 75% of ever-treated villages are
already treated at wave 1, so the identifying transitions are a small tail. (ii) Cohort
assignment is itself mismeasured before 2013 by magnitude-selected raster availability.
(iii) Prior work established that cohort effects flip sign by calendar wave — the 2018
cohort significantly positive, the 2021 cohort significantly negative — which is the
signature of forcing era-specific effects into one absorbing state. (iv) An earthquake is
not an absorbing treatment; nothing about a village is permanently "shaken".

### E2 — Effect of exposure during the outcome reference window (contemporaneous)

| | |
|---|---|
| Treatment | `d6_w0 = 1` if MMI ≥ VI inside `(E−12, E]` |
| Outcome | conflict in the same window |
| Interpretation | none that is causal |

**Verdict: unsuitable as a causal estimand.** By construction the outcome window opens
before the shock. For a quake in month *m* of the window, the outcome counts brawls in the
`m` months before it as well as the `12 − m` months after. The estimand mixes pre- and
post-treatment outcome in proportions determined by the shock's calendar position.
88% of the `w0` cell is the single wave-2005 Aceh event.

Retain only as a descriptive contrast and as the "impact-year" row of a horizon table.

### E3 — Horizon-aligned episodic exposure (distributed lag over 12-month bands)

| | |
|---|---|
| Treatment | `d6_wk = 1` if MMI ≥ VI in `(E − 12(k+1), E − 12k]`, k = 0,1,2,3, entered jointly |
| Outcome | conflict in `(E−12, E]` |
| Unit | village × wave |
| Timing | episodic; each band has a known horizon |
| Comparison | same village in waves without exposure in band *k*, plus other villages |
| Interpretation | β_k = effect of a damaging shock on conflict reported at horizon *k* |
| Assumptions | conditional on village and wave FE, band-*k* exposure is as good as random |

This is the estimand that respects the PODES measurement structure, and it was the leading
candidate entering Gate 3. Its treatment object already exists in the pipeline
(`06_build_exposure_windowed_p2005.py:48-52`, `d6_w0`–`d6_w3`, May-aligned).

**Verdict: rejected on evidence generated in this audit.** See Gate 3, Design B. The
horizon profile is non-monotonic, peaking at 24–36 months and near zero at 0–12; the
peak coefficient decomposes into two wave-cells, one of which is the COVID recall window;
and the future-exposure placebo rejects.

### E4 — Effect of shaking intensity within an earthquake footprint

| | |
|---|---|
| Treatment | village MMI within a given shock's footprint, continuous or above/below VI |
| Outcome | conflict in the window at a known event time relative to that shock |
| Unit | village × wave, stacked by shock |
| Timing | event time defined by the shock's own date |
| Comparison | villages struck by the **same** earthquake at **lower** intensity |
| Interpretation | effect of crossing the damage threshold, among villages that all felt the shock |
| Assumptions | conditional on stack × village and stack × wave FE, within-footprint intensity is unrelated to conflict trends |

**Verdict: the only candidate that survives Gate 3.** Its decisive property is that the
treated and control villages share the same shock, the same calendar wave, and largely the
same region, so any wave-specific confounder — a pandemic, a national policy, a regional
economic shock — differences out by construction rather than by assumption.

### E5 — Cumulative or repeated exposure

| | |
|---|---|
| Treatment | count of damaging shocks to date, or `D_exposure_rate` |
| Interpretation | effect of accumulated seismic experience |

**Verdict: unsuitable.** The dose is dominated by censored pre-panel history, the
denominator is the magnitude-selected ShakeMap archive, and only 295 villages register
exposure in more than one interval under the current interval variable. A count built on a
53%-complete, severity-selected archive measures archive coverage as much as experience.

### E6 — Dynamic profile following a substantial earthquake

| | |
|---|---|
| Treatment | event-time indicators around one shock |
| Interpretation | path of the effect over event time |

**Verdict: feasible only inside E4, and only coarsely.** With 3–4 year wave gaps and a
12-month window, a single shock is observed at event times roughly 3 years apart. A dense
profile can only be assembled across shocks, using the fact that the phase of an
earthquake relative to the May enumeration cycle is set by tectonics. That phase variation
is genuinely exogenous and is the one piece of timing variation the data offer for free.

---

## Ranking

| rank | estimand | status |
|---|---|---|
| **1** | **E4 — within-earthquake intensity contrast** | primary candidate into Gate 5 |
| 2 | E6 — event-time profile, estimated inside E4 | secondary, needed for interpretation |
| 3 | E3 — horizon-aligned episodic panel | **demoted to falsification evidence**; it is the design whose failure diagnoses the others |
| 4 | E2 — contemporaneous | descriptive row only |
| 5 | E5 — cumulative | unsuitable |
| 6 | E1 — absorbing first exposure | unsuitable |

**Why E4 outranks E3.** Both fix the timing problem. Only E4 fixes the *comparison* problem.
E3 still compares shaken villages to unshaken villages in other parts of Indonesia, and the
evidence in Gate 3 shows that comparison is contaminated at a magnitude similar to the
effect itself. E4 restricts the comparison to villages that were all close enough to the
same rupture to feel it, differing only in how hard.

**What E4 gives up.** It cannot answer "what is the effect of earthquakes on communal
conflict in Indonesia". It answers a narrower question: among villages that felt a given
earthquake, does crossing the damage threshold change subsequently reported communal
conflict. That is a scope restriction, and it should be stated in the abstract rather than
discovered by a referee.
