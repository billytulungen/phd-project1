# Research Design — Decision Log

Running record of consequential research-design decisions. One entry per decision.
Format is fixed: DATE / QUESTION / ALTERNATIVES / EVIDENCE / DECISION / REASON / WHAT WOULD CHANGE IT.

Entries are append-only. If a decision is reversed, add a new entry that supersedes the
old one rather than editing history.

---

## D-001 — Which panel file is the object of the audit?

**DATE** 2026-08-13

**QUESTION** Several analysis panels exist side by side in `4. cleandata/`
(`analysis_panel_nb2005`, `_v2003`, `_v2005`, `_v2008`, `_v2011`). Which one defines
"the data" for this audit?

**ALTERNATIVES**
1. `analysis_panel_nb2005.dta` — the master's canonical output.
2. One of the `_v20xx` re-anchor vintages.
3. Audit all five in parallel.

**EVIDENCE FROM REPOSITORY**
- `PIPELINE.md:14-20` names `00_master_paper1_nb2005.do` the single entry point and
  `nb2005 / p2005` the primary baseline; vintage `b2003` is explicitly retired.
- `analysis_panel_nb2005.dta`: N = 303,457 = 43,351 villages × 7 waves, balanced,
  151 variables (verified in Stata, session `design_audit`).

**DECISION** Audit `analysis_panel_nb2005.dta` as the primary object. Treat the
`_v20xx` files as anchor-robustness variants, not as competing primaries.

**REASON** The master, the pipeline doc, and `main.tex` all agree on this file. Auditing
five panels in parallel would multiply work without changing the identification questions.

**WHAT WOULD CHANGE THIS** Evidence that `main.tex` headline numbers are actually produced
from a different file than the master's output.

---

## D-002 — The conflict recall window is a 12-month window ending 1 May of the wave year

**DATE** 2026-08-13

**QUESTION** What calendar interval does the PODES conflict outcome actually refer to?
This governs every timing decision downstream.

**ALTERNATIVES**
1. Calendar year of the wave label.
2. Calendar year preceding the wave label.
3. Rolling 12 months ending at enumeration.
4. A longer retrospective window (e.g. 3 years).

**EVIDENCE FROM REPOSITORY** Verified directly in the panel, not inferred from filenames.
`conflict_start` / `conflict_end` are stored `%td` dates and are constant within wave:

| wave | conflict_start | conflict_end | length |
|---|---|---|---|
| 2005 | 01may2004 | 01may2005 | 365 |
| 2008 | 01may2007 | 01may2008 | 366 |
| 2011 | 01may2010 | 01may2011 | 365 |
| 2014 | 01may2013 | 01may2014 | 365 |
| 2018 | 01may2017 | 01may2018 | 365 |
| 2021 | 01may2020 | 01may2021 | 365 |
| 2024 | 01may2023 | 01may2024 | 366 |

**DECISION** Adopt option 3 as the maintained measurement fact for the whole audit:
outcome at wave *t* refers to `(1 May t-1, 1 May t]`.

**REASON** It is stored in the data as a date, is exactly 365/366 days in every wave, and
matches the documented May enumeration month (`CLAUDE.md`, "PODES Wave & Field Month").

**WHAT WOULD CHANGE THIS** A questionnaire showing the conflict item uses a different
reference period than the survey's general 12-month convention in any wave. This is
delegated to the outcome auditor and is tracked as **OQ-001** until confirmed against the
raw instrument rather than against the pipeline's own assumption.

---

## D-003 — Provisional: the panel-wide estimand is not the right target

**DATE** 2026-08-13

**QUESTION** Should the audit try to rehabilitate the panel-wide
"effect of earthquake exposure on communal conflict in Indonesia" estimand?

**ALTERNATIVES**
1. Rehabilitate it with better controls / better treatment coding.
2. Replace it with a horizon-explicit, window-aligned estimand.
3. Replace it with a within-earthquake cross-sectional-intensity estimand.

**EVIDENCE FROM REPOSITORY** (all computed this session)
- The outcome observes **31.6%** of calendar months between May 2005 and May 2024
  (72 observed months out of 228).
- Among 21,592 village-event exposures at MMI ≥ VI, the horizon from quake to the end of
  the first observing recall window has **median 7.6 months and IQR 1.1–27.9 months**,
  range 0.2–36 months.
- **52.2%** of those exposures are *contemporaneous*: the quake falls inside the very
  12-month window the outcome asks about, so part of the recall period precedes treatment.

**DECISION** Provisional, pending Gates 2–5: do not rehabilitate the panel-wide estimand
as the primary. Carry options 2 and 3 forward as the live candidates.

**REASON** A pooled "ATT" over these exposures averages effects measured anywhere from
0 to 36 months after the shock, with weights set by the accident of the earthquake
calendar relative to a fixed May enumeration date. That is an incoherent estimand before
any question of confounding arises.

**WHAT WOULD CHANGE THIS** A demonstration that the effect is flat in horizon over
0–36 months, which would make the horizon mixture harmless. This is testable and is
listed as a Gate 7 falsification test.

---

## D-004 — Aceh does not have to be excluded on confounding grounds

**DATE** 2026-08-13

**QUESTION** Aceh supplies 42.5% of all MMI ≥ VI village-event exposures (Aceh + North
Sumatra = 70.4%), and its post-2004 period contains the Helsinki peace agreement and the
BRR reconstruction programme. Does the identifying variation have to be re-cut to exclude it?

**ALTERNATIVES**
1. Drop Aceh from the primary sample.
2. Keep Aceh, report the drop-Aceh variant as robustness.
3. Treat Aceh as a separate case study.

**EVIDENCE FROM REPOSITORY** Province shares computed from
`3. temp/mmi_event_native_b2005.csv` (May 2004 – May 2024, MMI ≥ VI): Aceh 42.5%,
Sumut 27.9%, Sumbar 6.7%, Sulteng 4.0%. `main.tex:2980-2999` already reports dropping
Aceh province entirely, giving **−0.0196** against a headline of −0.0202.

**DECISION** Option 2. Do not re-cut the design around Aceh.

**REASON** The concentration is real and must be disclosed, but the estimate is
insensitive to removing 42.5% of the exposure mass, so co-timed Aceh-specific shocks
(Helsinki, BRR) are not driving the headline. The concentration matters for *external
validity* and for how the contribution is framed, not for internal validity.

**WHAT WOULD CHANGE THIS** Finding that the drop-Aceh estimate is itself driven by North
Sumatra alone, i.e. that the result rests on one contiguous rupture zone rather than on
many independent shocks. This is a Gate 4 (independent-shock count) question, not an
Aceh question.

**AMENDED 2026-08-13 after referee review — this decision does not transfer to the
primary design.** The −0.0196 drop-Aceh robustness belongs to the **retired absorbing
panel design**. In the preferred within-earthquake sample (bal14), Pidie Jaya — an Aceh
shock — supplies **1,092 of roughly 2,245 treated villages, 49% of the treated mass**.
Dropping Aceh there is not a robustness check; it removes half the design. No such estimate
exists. The decision to keep Aceh stands for the panel design; for the primary design the
question is reopened and is now part of the mandatory leave-one-shock-out (OQ-011).

---

## D-005 — The pipeline's "lag" is not a lag

**DATE** 2026-08-13

**QUESTION** `CLAUDE.md` declares the main equation uses `L1_mmi_mean` and that treatment
must "always lag by one period". Does `L1` in fact precede the outcome window?

**ALTERNATIVES**
1. It is a genuine lag; the declared equation is sound.
2. It is contemporaneous; the declared equation cannot be read causally.

**EVIDENCE FROM REPOSITORY** `12b_merge_mmi_p2005.do:153-157` merges exposure on
`year = field_year − 1`, a **calendar** year, and labels it *"max in (field_year-1)"*. The
outcome window is May-to-May. For every wave, calendar year *t−1* overlaps the window
`(1 May t−1, 1 May t]` over May–December — **eight of twelve months are inside the outcome
window**, four precede it. Confirmed by counts: `L1_D_mmi6` flags 2,695 in-sample villages
in wave 2005, which is the 26 December 2004 Aceh event, an event inside that window.

**DECISION** Option 2. Treat `L1_*` as a contaminated timing variable. Do not use it in any
specification presented as causal. Use the May-aligned windowed objects `d6_w0`–`d6_w3`
(`06_build_exposure_windowed_p2005.py:48-52`) wherever a panel timing variable is needed.

**REASON** Two-thirds of the treatment window lies inside the outcome window, so part of
the measured conflict precedes the shock.

**WHAT WOULD CHANGE THIS** Nothing; this is arithmetic, verified in code and in counts.

---

## D-006 — The panel-wide design is rejected, and the horizon fix does not rescue it

**DATE** 2026-08-13

**QUESTION** Gate 2 ranked the horizon-aligned episodic panel (E3 / Design B) as the
leading candidate because it respects the PODES measurement structure. Does it survive?

**ALTERNATIVES**
1. Adopt Design B as primary; the timing fix resolves the earlier failures.
2. Reject Design B; the problem is the comparison group, not the timing.

**EVIDENCE FROM REPOSITORY** All computed this session on `analysis_panel_nb2005.dta`
merged with `exposure_windowed_nb2005.csv`, village FE + wave FE, clustered on village.

- The horizon profile is not a decay shape: `conflict_gate` gives +0.0021 at 0–12 months,
  −0.0065 at 12–24, **−0.0184 at 24–36**, +0.0015 at 36–48. Same pattern for every outcome.
- The 24–36 month coefficient decomposes into two wave-cells: wave 2014 (−0.0137, p < 0.001,
  698 villages) and **wave 2021 (−0.0418, p < 0.001, 769 villages)**. Waves 2008, 2011 and
  2018 give positive, insignificant coefficients at the same nominal horizon. Wave 2021's
  recall window is May 2020 – May 2021, the pandemic year, into which Palu and Lombok fall.
- **The future-exposure placebo rejects.** Shaking 12–24 months *after* enumeration predicts
  conflict already reported: gate +0.0083 (p = 0.050), intergroup +0.0108 (p = 0.007),
  `conflict_desa` +0.0076 (p = 0.020). Joint lead tests: intergroup p = 0.023,
  `conflict_desa` **p = 0.0056**.

**DECISION** Option 2. Reject Design B as primary. Retain the distributed lag and the lead
test as **diagnostics**, and report them in the paper as evidence against panel-wide
identification.

**REASON** Fixing the timing did not fix the estimate. Future earthquakes cannot cause past
conflict, so non-zero leads are pure confounding, and they are of the same order of
magnitude as the estimated effect. Villages in Indonesia's seismic zones that are about to
be shaken are not on the same conflict trajectory as those that are not, conditional on
village and wave fixed effects.

**Fair qualification, to be stated in the paper**: the leads are **positive** while the
effects are negative, so if the same confounding operates at lags it would attenuate rather
than manufacture the negative finding. The result is not created by this bias. But the
design cannot deliver a credible magnitude.

**WHAT WOULD CHANGE THIS** A demonstration that the lead coefficients are mechanically
induced by the band construction, the 6% zero-filled merge, or serial correlation rather
than by confounding. This is a live question and has been put to the referee.

---

## D-007 — Within-earthquake intensity contrast is the primary design

**DATE** 2026-08-13

**QUESTION** Which design becomes primary once A and B are rejected?

**ALTERNATIVES**
1. Within-earthquake stacked intensity contrast (D).
2. Continuous dose on the panel (C).
3. Local spatial comparison at the damage contour (E).
4. Abandon the causal claim and write a descriptive paper.

**EVIDENCE FROM REPOSITORY** Scoring in `05_preferred_design.md` (32/45 for D against
31 for B, 24 for E, 18 for C, 16 for A, 9 for F). The decisive property is structural
rather than numerical: in Design D treated and control villages share the shock, the date
and the wave, so every wave-specific confounder — including the pandemic that dominates the
w2 coefficient in Design B — is differenced out by construction rather than by assumption.

**DECISION** Option 1, with C as a functional-form variant inside it and E as a bandwidth
robustness. Add a new requirement: **the horizon of each stack must be reported**, since the
horizon at which each stack's rel = 0 outcome is measured ranges from 0.2 to 33.1 months
and is now tabulated exactly.

**REASON** It is the only design that removes the failed comparison from the estimator.

**WHAT WOULD CHANGE THIS** The horizon-stratified estimate (test F1) concentrating in the
long-horizon band, which would reproduce the Design B failure pattern inside Design D.

---

## D-008 — The intensive margin should be built

**DATE** 2026-08-13

**QUESTION** The outcome is binary at a base rate of 1.3–4.1% and the reported effect is
below the design's own minimum detectable effect. Is a better-powered outcome available?

**ALTERNATIVES**
1. Keep the binary outcome.
2. Build a harmonized event-count outcome for 2008–2024 from raw PODES.
3. Build a casualty outcome.

**EVIDENCE FROM REPOSITORY** PODES records an event **count per conflict type** in every
wave from 2008 (`r1201b*_` in 2008; `r1301b*k` in 2011; `r1301b*_` in 2014;
`r1301b*k2` in 2018/2021/2024), top-coded around 8–9. Only the 2024 counts survive cleaning
(`clean_podes_0024.do:13210-13213`). Casualty counts exist for 2002/2005/2008 but the format
breaks to a binary Ada/Tidak from 2011, so a harmonized casualty panel is not feasible.

**DECISION** Option 2. Build the count outcome for 2008–2024 as a secondary outcome. Do not
pursue option 3.

**REASON** It raises power without touching the identification strategy, and it is the only
route to power identified in this audit that does not require new data. The design's MDE at
80% power is roughly 56% of the treated baseline while the estimated effect is 44% of it.

**WHAT WOULD CHANGE THIS** Finding that the count is effectively binary in practice — if
almost every positive village reports exactly one event, the count adds nothing. Check the
distribution before building.
