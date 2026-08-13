# Gate 6 — Inference and Spatial Dependence

**Date** 2026-08-13

Inference is decided only now, because the level of clustering must follow the level at
which the identifying shock occurs — not convention, and not whatever gives the smallest
standard error.

---

## 1. At what level does the identifying shock occur?

**The earthquake.** In the primary design, treatment status is realised when a rupture
occurs and its shaking field is drawn across a set of villages. Every village in a stack
receives its treatment from one common event. Two villages in the same footprint do not
carry independent information about the effect of shaking.

That makes the shock — not the village, not the district, not the province — the unit of
independent variation, and it means **the effective number of observations for inference is
14 to 27, not 303,457**.

Sources of dependence, and how each is handled:

| dependence | why it exists | handled by |
|---|---|---|
| Repeated observations within a village | same village across waves | village FE + village-level clustering is *insufficient* alone |
| Villages hit by the same earthquake | one shock, one shaking field | **clustering on shock** — the binding one |
| Spatial correlation in conflict | conflict diffuses across neighbouring villages | Conley spatial HAC as a cross-check |
| District-level dependence | shared administration, policing, budgets | district clustering as a cross-check, not the primary |
| Survey-wave common shocks | pandemic, national policy, questionnaire changes | wave FE within stack; differenced out in Design D |

**Do not cluster on province or district as the primary.** Province clustering would be
defensible only if shaking fields respected provincial borders, which they do not: the
Padang 2009 and Pidie Jaya 2016 footprints each span multiple kabupaten, and the Sunda
megathrust sequence spans several provinces.

---

## 2. Recommended inference

**Primary: wild cluster bootstrap on the shock**, Webb weights, ≥ 9,999 replications.

With 14 to 27 clusters, the cluster-robust t-statistic over-rejects. Prior work already
established the practical consequence: the wild cluster bootstrap moved the gate dose
p-value from 0.076 to 0.031 and the intergroup DiD from 0.122 to 0.033, while leaving the
`conflict_ws` and `conflict_warga` series null at p = 0.17–0.36. Tightening only where
signal exists and leaving nulls null is the credible pattern.

Two operational traps, both already paid for:

- `boottest` fails with `rc=198` after `reghdfe` with more than one absorbed fixed-effect
  set. Use Frisch–Waugh–Lovell residualisation, and **verify that the residualised
  coefficient equals the absorbed one before bootstrapping**. That guard correctly caught
  `conflict_noncom` and `conflict_gate_only`, where outcome missingness put the two
  residualisations on different samples.
- Concurrent Stata processes writing fixed paths in `3. temp/` produce duplicated output
  rows. This has already corrupted two result tables.

**Secondary: Conley spatial HAC**, reported at more than one distance cutoff. Its role is to
show the result is not an artefact of the clustering choice, not to replace shock-level
inference.

**Do not use naive within-footprint permutation.** This was tried and is invalid.
Reshuffling MMI across villages inside a footprint returned 0/300 in all four cells
(p = 0.0033, the floor), and the diagnostic showed the permuted null is 4–5× too narrow:
SD(permuted)/SE(clustered) = 0.19–0.24, against 2.68 for a structure-preserving spatial
placebo. Reshuffling destroys the spatial smoothness of both MMI and conflict, so it tests
a null no one believes.

A valid design-based test must preserve spatial structure — **rotate or translate the
intensity field over the same geography** rather than shuffling village labels. Always
store the permuted coefficients rather than only counting exceedances, or the failure is
undiagnosable.

---

## 3. The effective number of independent shocks

The nominal count is 27 after merging events within 7 days with ≥ 0.50 footprint overlap
(only Bengkulu 2007 M8.4 + M7.9 merges under that rule). That rule is too permissive for
inference.

**Tectonic dependence is not captured by a 7-day window.** Bengkulu 2007, Bukittinggi 2007,
Padang 2009, Aceh Bireun 2013 and Pidie Jaya 2016 all sit on the Sumatran subduction/
Sumatran fault system, and Aceh plus North Sumatra supply **70.4%** of all MMI ≥ VI
village-event exposure. Shocks on the same fault system, striking overlapping populations
within a few years, are not independent draws.

**Requirement.** Report the shock count under an explicit dependence rule — for example
grouping by tectonic province or by footprint overlap of any degree — and show the main
estimate clustered at that coarser level. If the result survives clustering on roughly
8–12 tectonic groups rather than 27 events, that is a much stronger statement than the
current one. If it does not, the paper must say so.

**Leave-one-shock-out is mandatory**, not optional, because several bal14 stacks contribute
only 12–17 villages at MMI ≥ VI while Padang and Pidie Jaya contribute over 1,000 each.

---

## 4. Spillovers

The distinction that matters: a **SUTVA violation** contaminates the control group and
biases the estimate; an **alternative exposure** is a real economic effect operating on
untreated units and is itself a finding. These require different treatment and the project
has conflated them in the past.

Plausible channels: displacement of population into neighbouring villages; reallocation of
policing and administrative capacity within a district; targeting of relief and
reconstruction spending; conflict relocating rather than disappearing; shared markets and
damaged connecting infrastructure.

**Existing evidence, and why it is unsettled.** The estimated spillover **flips sign with
the treatment definition**: negative under the absorbing definition (consistent with
diffusion), positive and decaying to zero by 100 km under the episodic definition
(consistent with displacement). More adversely, a continuous neighbour-share specification
kills the direct treatment effect at all four radii tested. A result that reverses with the
treatment definition is not evidence about spillovers; it is evidence that the spillover
design inherits whatever was wrong with the treatment definition.

**What follows for the primary design.** Inside a stack the issue is sharper and more
tractable: control villages are *in the same footprint*, often adjacent to treated ones, so
they are the units most exposed to displacement and relief reallocation. If damaged villages
export conflict to their neighbours, the within-footprint contrast **overstates** the
decline; if relief flows to the whole footprint, it understates it.

**Required, and currently missing:**
1. A distance-to-nearest-treated-village gradient *within* the control group of each stack.
   If the control villages closest to the damage zone differ from those at the footprint
   edge, SUTVA is violated and the direction is identified.
2. A donut specification excluding control villages within a stated distance of any treated
   village, with the estimate reported for at least two donut radii.
3. Matching spatial comparisons on **neighbour count**, not on radius — the project's 50 km
   is comparable to 500 km in the studies it benchmarks against, and radius-based
   comparisons across settings are meaningless without that adjustment.

---

## 5. Summary of inference requirements

| requirement | status |
|---|---|
| Cluster on shock, not district or province | established |
| Wild cluster bootstrap as the authoritative p-value | implemented, with FWL workaround |
| Report shock count under a tectonic-dependence rule | **not done** |
| Leave-one-shock-out | **required, given 12–17 village stacks** |
| Conley spatial HAC at multiple cutoffs | partially done |
| Structure-preserving (rotation/translation) randomisation inference | **not done**; naive permutation invalid and must not be cited |
| Within-stack donut and distance-to-treated gradient | **not done** |
| Neighbour-count-matched spatial comparison | **not done** |
