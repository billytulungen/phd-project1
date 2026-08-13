# Open Questions

Unresolved items that must not disappear from the workflow. Each carries an owner, a
resolution route, and a statement of what it blocks. Items are closed only by evidence,
and closure is recorded in `DECISIONS.md`.

Status legend: **OPEN** / **IN PROGRESS** / **RESOLVED** / **UNKNOWN — REQUIRES USER INPUT**

---

## OQ-001 — Is the conflict recall period 12 months in *every* wave, per the raw instrument?

**Status** **RESOLVED 2026-08-13 — yes, uniformly 12 months.** Verified against the original
questionnaires in `0. dataset/kuesioner/`: every wave 2003–2024 asks "selama setahun
terakhir". No wave uses a multi-year window or a named calendar year. What changes is the
*object* — 2003 asks about "konflik" (broader), 2005 onward about "perkelahian massal" —
and the cleaner already refuses to treat 2002 as comparable
(`clean_podes_0024.do:7193-7201`). One residual: the 2002 field month is
**UNKNOWN — REQUIRES USER INPUT** (`CLAUDE.md` says August; the questionnaire prints
"Juni 2002" as a code-vintage column). Immaterial unless wave 2002 is used.

*Original entry retained below for the record.*

**Why it matters** The whole timing analysis in Gate 1C rests on the recall window being
`(1 May t-1, 1 May t]`. That is verified in the *pipeline's own* `conflict_start` /
`conflict_end` variables, which is a statement about what the code assumes, not about what
the questionnaire asks. If any wave uses a longer reference period, the horizon
calculations for that wave are wrong.

**Blocks** Gate 2 estimand ranking; the horizon-band design.

**Resolution route** Verbatim question text from the raw PODES questionnaire for each wave.

---

## OQ-002 — Is `L1_D_mmi6` a lag at all?

**Status** **RESOLVED 2026-08-13 — no.** Confirmed at `12b_merge_mmi_p2005.do:153-157`:
the merge key is `year = field_year − 1`, a calendar year. Eight of its twelve months fall
**inside** the May-to-May outcome window. See `DECISIONS.md` D-005. Consequence: the main
equation declared in `CLAUDE.md` does not estimate a lagged effect, and `L1_*` must not be
used in any specification presented as causal.

**Why it matters** `CLAUDE.md` states the treatment must "always lag by one period" and the
main equation uses `L1_mmi_mean`. The variable label in the panel reads
*"=1 if MMI>=VI in (field_year-1)"* — a **calendar year**, while the outcome window is
May-to-May. For wave 2005, `L1` is calendar 2004 and the recall window is May 2004 – May
2005, so the two overlap over May–Dec 2004. The "lag" is therefore roughly two-thirds
contemporaneous with the outcome window rather than prior to it.

Counts at MMI ≥ VI (in-sample, verified): wave 2005 = 2,695 villages flagged by `L1_D_mmi6`
— that is the 26 December 2004 Aceh-Andaman event, which sits *inside* the 2005 recall
window.

**Blocks** Any causal reading of the paper's declared main equation.

**Resolution route** Read the construction of `L1_*` in `05c_mmi_join_nb2005.do` /
`07b_merge_nb2005.do` and state, per wave, the exact calendar interval `L1` covers and its
overlap with `(conflict_start, conflict_end]`.

---

## OQ-003 — Two mutually inconsistent cohort variables

**Status** OPEN

**Why it matters** First-exposure cohort sizes differ depending on which exposure object
builds them. From `D_exposure_interval` in the primary panel (verified this session):
G2=1,149, G3=1,607, G4=544, G5=1,190, **G6=94**, G7=309, never-exposed 38,458.
Project memory records a `g_wave` built from event dates in which the 2021 cohort carries
roughly 721 villages. Both cannot be right, and the 2021 cohort is the one containing Palu
and Lombok.

**Blocks** Any staggered/cohort design; Gate 4 cohort feasibility counts.

**Resolution route** Locate every cohort variable in the pipeline, print its construction,
and reconcile against event dates. The known `D_exposure_interval` defect (calendar-year
arithmetic on a May-enumerated survey) is the likely cause and is documented, but the audit
must confirm which variable each reported result actually used.

---

## OQ-004 — Wave 2021 is the COVID recall window

**Status** OPEN

**Why it matters** The 2021 outcome refers to May 2020 – May 2021. Measured conflict falls
sharply in that wave (`conflict_gate` 0.0414 in 2018 → 0.0216 in 2021, a 48% drop) and
recovers partially in 2024 (0.0282). Separately, Palu (Sep 2018) and Lombok (Aug 2018) are
first observed in exactly this window, at a horizon of 19–33 months.

Wave fixed effects absorb the *common* pandemic drop. They do not absorb any interaction
between pandemic restrictions and the characteristics of the villages that happen to be in
the 2021 exposure cohort.

**Blocks** Interpretation of the 2021 cohort; any design leaning on the two largest and
most-studied Indonesian earthquakes of the panel.

**Resolution route** Either (a) a design where the 2021 cohort is not load-bearing, or
(b) an explicit test of whether the treatment effect in wave 2021 differs from other waves
once horizon is held fixed. Note this cannot be fully resolved — it is a scope condition to
be disclosed, not a bug to be fixed.

---

## OQ-005 — What is the effective number of independent shocks?

**Status** OPEN

**Why it matters** 43,351 villages and 303,457 observations are not 303,457 pieces of
information. The exposure mass concentrates on a small number of ruptures: Aceh 42.5% and
North Sumatra 27.9% of MMI ≥ VI village-events, and these are largely one tectonic sequence
(the 2004–2012 Sunda megathrust rupture and its aftershocks). Two catalogued events already
known to be a single physical shock (Bengkulu 2007 M8.4 plus its M7.9 aftershock) must be
merged or stack-clustered standard errors are too small.

**Blocks** Gate 6 inference; the credibility of any clustered or bootstrap p-value.

**Resolution route** Build an explicit shock list with dates, magnitudes, footprints, and a
spatial/temporal overlap rule that merges physically dependent events. Report the count
before and after merging.

---

## OQ-006 — Does the outcome instrument itself respond to treatment?

**Status** OPEN — carried forward from prior work, still the most serious unresolved threat

**Why it matters** Conflict is self-reported by the village head in villages physically
damaged months earlier. In any design where the treatment/control boundary is the damage
boundary, a negative coefficient is exactly what pure reporting disruption also predicts.

Prior work narrowed but did not close this: item non-response across the damage threshold
is flat (ruling out the mechanical version), while behavioural placebo items move in both
directions and none is significant.

**Blocks** The causal interpretation of the headline sign, on every design considered.

**Resolution route** Cross-check against an outcome that does not pass through the village
head. The structural obstacle is documented: there is no era in which both the treatment
and an independent outcome are well measured (SNPK covers 2005–2014 at kabupaten level,
ACLED covers 2015–2024 at a base rate seven times lower than PODES).

---

## OQ-007 — Does exposure change whether a village is observed at all?

**Status** **RESOLVED 2026-08-13 — no, once wave composition is held fixed.** Wave-stratified
pooled difference in next-wave attrition between exposed and unexposed villages is
**−0.12 pp** (one positive cell, 2008, +0.53 pp p = 0.025; one negative, 2018, −0.67 pp
p = 0.004). The large raw gap (2.11% vs 0.97%) is composition: 12,008 of 15,690 first
exposures sit in the high-attrition 2005 → 2008 transition. Exposure does not predict
village splitting (Welch t = −0.18). The conflict gate is missing *less* after exposure
(−0.018 pp, wave-stratified).

**One residual, carried forward:** `police` is missing for 2.66% of exposed village-waves
and 0% of unexposed. All 485 cases are West Sumatra 2011, where the *nagari* questionnaire
layout gap coincides with the Padang 2009 footprint. The conflict gate is unaffected, but
any 2011 specification whose controls drop those rows differentially trims the treated
group in that wave's most-exposed province. Check control-driven sample changes in 2011.

*Original entry retained below for the record.*

**Why it matters** If earthquake exposure predicts attrition, village splitting, or
crosswalk failure, then treatment affects panel membership and the balanced panel is a
selected sample. The panel is *exactly* balanced at 43,351 × 7, which is itself a signal
that balancing was imposed rather than observed — the villages that failed to balance are
outside the file.

**Blocks** Whether the balanced panel can be used at all, or whether the unbalanced panel
must be primary.

---

## OQ-009 — Does the horizon-stratified within-earthquake estimate hold up?

**Status** OPEN — **the single highest-priority unanswered question**

**Why it matters** The horizon at which each stack's rel = 0 outcome is measured ranges from
0.2 to 33.1 months (table in `04_design_feasibility.md`). The panel design was rejected
partly because its "effect" appeared only at a 24–36 month horizon and decomposed into two
wave-cells. If the within-earthquake estimate shows the same pattern — concentrated at long
horizons, driven by the Palu/Lombok stacks whose rel = 0 wave is the pandemic window — then
the primary design fails for the same reason its predecessor did.

**Encouraging prior**: the two largest stacks, Padang (1,224 treated villages, horizon
7–19 months) and Pidie Jaya (1,092, horizon 4.8–16.8), sit at short-to-medium horizons and
together supply roughly half the treated mass. Palu and Lombok (731 combined) sit at
19–33 months.

**Resolution route** Test F1 in `07_falsification_matrix.md`.

---

## OQ-010 — Is the lead-placebo failure real or mechanical?

**Status** OPEN — put to the referee

**Why it matters** The rejection of the panel design rests on it. Candidate mechanical
explanations that must be ruled out before the result is reported: overlapping construction
of the w-bands across adjacent waves; the 6.0% of panel rows unmatched in the
windowed-exposure merge and zero-filled; serial correlation in conflict combined with
clustered aftershock sequences; and the fact that a village shaken at *t+1* is often the
same village shaken at *t−1* in a long rupture sequence, which would induce a lead
coefficient without any confounding of trends.

That last channel is the most serious and is directly testable: restrict to villages whose
lead exposure comes from a shock **not** part of a sequence they were already exposed to.

---

## OQ-008 — Is there any intensive-margin outcome?

**Status** **RESOLVED 2026-08-13 — yes, and it is being discarded.** PODES records an event
**count per conflict type** in every wave from 2008 (`r1201b*_`, `r1301b*k`, `r1301b*_`,
`r1301b*k2`), top-coded around 8–9. Only the 2024 counts survive cleaning
(`clean_podes_0024.do:13210-13213`). Casualty counts exist for 2002/2005/2008 but the format
breaks to binary from 2011, so a harmonized casualty panel is **not** feasible. Cause codes
exist 2008–2024 but the scheme changes three times; only 2014+ are bitmask-comparable.

Action recorded as `DECISIONS.md` D-008: build the 2008–2024 count outcome, after first
checking whether the count is effectively binary in practice.

*Original entry retained below for the record.*

**Why it matters** With a binary outcome at a base rate of 1.3–4.1%, power is
poor and the estimand is confined to the extensive margin. If PODES records counts of
events, casualties, or the cause of the brawl, a richer and better-powered outcome may
exist and would change the design.
