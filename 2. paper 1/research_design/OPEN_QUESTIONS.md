# Open Questions

Unresolved items that must not disappear from the workflow. Each carries an owner, a
resolution route, and a statement of what it blocks. Items are closed only by evidence,
and closure is recorded in `DECISIONS.md`.

Status legend: **OPEN** / **IN PROGRESS** / **RESOLVED** / **UNKNOWN — REQUIRES USER INPUT**

---

## OQ-001 — Is the conflict recall period 12 months in *every* wave, per the raw instrument?

**Status** IN PROGRESS (delegated to outcome auditor)

**Why it matters** The whole timing analysis in Gate 1C rests on the recall window being
`(1 May t-1, 1 May t]`. That is verified in the *pipeline's own* `conflict_start` /
`conflict_end` variables, which is a statement about what the code assumes, not about what
the questionnaire asks. If any wave uses a longer reference period, the horizon
calculations for that wave are wrong.

**Blocks** Gate 2 estimand ranking; the horizon-band design.

**Resolution route** Verbatim question text from the raw PODES questionnaire for each wave.

---

## OQ-002 — Is `L1_D_mmi6` a lag at all?

**Status** OPEN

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

**Status** IN PROGRESS (delegated to crosswalk auditor)

**Why it matters** If earthquake exposure predicts attrition, village splitting, or
crosswalk failure, then treatment affects panel membership and the balanced panel is a
selected sample. The panel is *exactly* balanced at 43,351 × 7, which is itself a signal
that balancing was imposed rather than observed — the villages that failed to balance are
outside the file.

**Blocks** Whether the balanced panel can be used at all, or whether the unbalanced panel
must be primary.

---

## OQ-008 — Is there any intensive-margin outcome?

**Status** IN PROGRESS (delegated to outcome auditor)

**Why it matters** With a binary outcome at a base rate of 1.3–4.1%, power is
poor and the estimand is confined to the extensive margin. If PODES records counts of
events, casualties, or the cause of the brawl, a richer and better-powered outcome may
exist and would change the design.
