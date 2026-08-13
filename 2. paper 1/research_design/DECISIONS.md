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
