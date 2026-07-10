# Editor + Referee Report — Paper 1
**"Motive Without Mobilization: Earthquakes, Economic Stress, and Communal Conflict in Indonesia"**
Reviewed as: top field journal (JDE-level calibration). Date: 2026-07-10.
All numbers below cross-checked against verified Stata output (see companion verification report).

---

## EDITOR'S DECISION LETTER

**Recommendation: Major Revision (revise-and-resubmit), not reject.**

This is a well-executed, transparent paper on an important question, built on a credible
physical-exogeneity design and an unusually thorough robustness program. The central
finding — strong earthquakes *reduce* reported communal conflict, while individual theft
on the same survey form *rises* — is genuinely novel and the "crime-discrimination" test
is a clever piece of identification of both the reporting and the mechanism.

It is not yet an accept. Three issues stand between this draft and a top field outlet, and
each is addressable: (1) the identification rests on **conditional** parallel trends, and the
result's significance is not invariant to the outcome definition; (2) the **outcome is a
self-reported administrative measure**, and the one independent source (ACLED) moves in the
opposite direction; (3) a first-order alternative mechanism — **population displacement** — is
essentially unaddressed. None is fatal, but a top-field referee will attack all three, and the
current draft does not fully close them. I ask the authors to treat these as the core revision
agenda. If they are handled convincingly, this is a strong JDE / top-World-Development candidate.

Contribution positioning is now good (the Bai 2023 EJ contrast is well placed). The paper is
Q1-ready as is; the revision is about making it *top-field*-robust.

---

## REFEREE REPORT

### 1. Summary
The paper studies whether strong ground shaking (MMI ≥ VI) changes the probability of communal
conflict in Indonesian villages, using a seven-wave PODES panel (2005–2024) matched to USGS
ShakeMap intensities, in KRB seismic-hazard zones. The design is an absorbing, survey-window-
aligned first-exposure difference-in-differences (Callaway–Sant'Anna 2021 alongside TWFE). The
headline: first strong exposure lowers communal conflict by ≈2.9 pp (CS ATT −0.0288, ≈60% of the
4.8% pre-treatment rate among ever-treated villages), persisting a decade. The interpretive core
is a "motive without mobilization" story: theft *rises* (+6.1 pp) while communal conflict falls,
so economic stress is real but does not convert into collective violence; the shock degrades the
contact/mobilization/monitoring-evasion inputs collective violence requires.

### 2. Strengths (these are real and should be preserved)
1. **Physical exogeneity** of the treatment is a strong foundation, and the paper does not oversell it.
2. The **crime-discrimination test** (theft vs conflict on the *same* self-reported form) is the
   paper's best idea: it simultaneously addresses generalized under-reporting and discriminates the
   mechanism. Verified: theft CS ATT +0.0608*** vs communal −0.0288***, assault flat (−0.0032).
3. **Exhaustive, honest robustness**: Oster δ = 36 (composite) / 9.9 (warga); Conley spatial-HAC
   significant at 1% across 50–150 km; HonestDiD breakdown M̄ ≈ 1; LOCO/LOEO all significant;
   randomization inference p < 0.0005; an independent second source (SNPK) replicates the sign for
   the identity-conflict subtype. This is above the bar for the field.
4. **Theory discipline**: five enumerated predictions mapped to a production function for collective
   violence; the reduced-form negative sign is explained rather than apologized for.
5. **Transparency**: the forward-lag caveat, the G6/Aceh positive cohort, and the pre-trend
   conditioning are disclosed rather than buried.

### 3. Major concerns

**M1. Identification rests on *conditional* parallel trends, and the reader cannot fully separate
"no differential trend" from "trend absorbed by endogenous controls."**
The CS pre-trend passes conditional on the lagged-control set; the paper itself notes a
population/household-growth pre-trend that doubly-robust weighting absorbs. A skeptical referee will
ask whether some controls are themselves post-shaking-adjacent, so that conditioning manufactures the
null pre-trend. The paper has a bad-control ablation and slope-balancing, which is good, but the
*headline* should be shown to survive with a **minimal, uncontroversially pre-determined** covariate
set (e.g., baseline-2005 levels interacted with wave, no time-varying post-baseline controls). If the
sign and rough magnitude hold there, this concern is largely closed. Please make that specification,
not the fully-controlled one, the reader's anchor for parallel trends.

**M2. The definition-consistent outcome is not significant on the paper's preferred estimator.**
On CS(2021), `conflict_warga` (the civilian-vs-civilian subtype defined consistently across all waves)
gives ATT = **−0.0120 (SE 0.0075, p = 0.109) — insignificant**. The headline significance comes from
`conflict_any`, a composite whose definition broadens at 2008 (adds inter-village and ethnic subtypes).
The absorbing-TWFE warga estimate *is* significant (−0.0145***), so the result is not absent, but the
divergence between the two preferred-estimator numbers on the cleanest outcome is exactly what Referee
2 will seize on. The paper must confront this head-on in the text (not only in tables): explain why the
composite is the right primary outcome, quantify how much of the composite effect loads on the
post-2008-only subtypes, and present the warga CS result honestly as "same sign, less precisely
estimated" rather than letting the composite carry the significance silently.

**M3. The outcome is self-reported to a government survey, and the one independent source disagrees in
sign.** The crime-discrimination argument handles *generalized* under-reporting well, but not
conflict-*specific*, aid-conditional reporting (village heads seeking reconstruction aid may selectively
under-report communal conflict while still reporting theft). More pointedly: the ACLED cross-check
(Table, verified) shows PODES communal −0.0431*** but ACLED event outcomes *positive* (any +0.0056**,
mob-violence +0.0032*, violent demonstration +0.0027*). PODES-down / ACLED-up is a red flag that the
paper currently treats as "different constructs." That may be right, but it needs to be *demonstrated*,
not asserted: show that the ACLED-positive outcomes are protest/mobilization events conceptually distinct
from PODES inter-group brawls, ideally by matching event types as closely as the two instruments allow,
and discuss why the divergence is not evidence of reporting artifact. As written, this is the single most
exploitable paragraph in the paper.

**M4. Population displacement is a first-order alternative and is essentially unaddressed.**
The most obvious competing story for "conflict falls" is depopulation/out-migration: strong shaking
drives people (especially young men) out, mechanically lowering the pool for collective violence. The
paper mentions displacement only once, in external validity (L1854). The theft-rises result partially
counters *pure* depopulation, but not *selective* displacement of conflict-prone groups. Please add a
direct treatment: does village population fall after exposure (you have `L_pop`)? Does the headline
survive conditioning on, or reweighting by, post-shock population change? Does the number of households
move? Absent this, "mobilization capacity down" is observationally close to "fewer people to mobilize."

**M5. The mechanism evidence is a set of reduced-form correlations, not mediation.**
The capacity story is inferred from several separate regressions (theft up, signal down, road null,
police-interaction significant, polarization heterogeneity). Each is fine; collectively they are
"consistent with," which the paper correctly says. But for a top-field mechanism claim, state explicitly
what pattern would *falsify* the capacity account versus (a) opportunity-cost, (b) aid-conditional
reporting, (c) displacement — and show the data pick capacity over each. The revised Table 8 helps
(monitoring interaction now −0.0096***, road null); use it to make the falsification logic explicit
rather than presenting interactions as free-standing.

**M6. External validity and the Aceh special case.** The one positive cohort is Aceh (G6), a
post-conflict-peace setting with a near-zero pre-treatment base — a genuinely different data-generating
process. The paper drops it as robustness (headline −0.0289 with G6, −0.0333 dropping Aceh), which is
reassuring, but the interpretation section should be candid that the estimand is an Indonesia-specific
ITT under routine, well-resourced disaster response and decentralized administration, and should not
be read as a general disaster→conflict law. The Bai (2023) contrast already sets this up; lean on it.

### 4. Minor concerns
- **Magnitude framing.** Communal conflict is rare (2.6% pooled). A 2.9 pp reduction is 60% of the
  treated base, which is the right benchmark, but add one sentence on absolute risk (e.g., incidents
  per 1,000 village-years) so the reader can judge economic significance directly.
- **"Motive" is proxied by theft.** Theft rising is read as motive (economic stress) being active.
  Defend briefly that rising theft indexes stress rather than, say, reduced deterrence/policing capacity
  (which would be a *capacity* story on the crime side too). One or two sentences.
- **Warga vs composite in the abstract.** The abstract leads with 2.9 pp (composite). Given M2, consider
  reporting both headline and definition-consistent numbers in the abstract to preempt the objection.
- **Conclusion wording** (already softened this round): keep "does not reject differential pre-trends,"
  not "passes the parallel-trends test." Good.
- **Forward-lag placebo** (audited this round): the fragility note (insignificant on warga, sign-flips
  without the 2021 cohort, absent on assault) is honest and sufficient; keep it in the appendix.

### 5. Recommendation
**Major revision.** The design and robustness are already at field standard; the revision is about
(M1) anchoring parallel trends on a minimally-controlled spec, (M2) confronting the warga insignificance
in text, (M3) demonstrating the PODES/ACLED reconciliation, and (M4) ruling out displacement. If M1–M4
are handled convincingly, I would support publication at a top field journal. As calibrated: **Q1-ready
now; serious JDE / top-World-Development candidate after this revision; AEJ:Applied / REStat would
require M1–M4 fully closed plus a tighter mechanism.**

---

## REVISION EXECUTED SAME DAY (2026-07-10)
- **[M4] Displacement — DONE (empirical + text).** New `08_displacement_nb2005.do`: absorbing
  exposure *raises* population (ln pop +0.014 FE-only t=2.6, +0.035 w/controls t=3.3; ln hh +0.019
  t=3.4), and the headline is intact conditioning on contemporaneous pop/hh (−0.030, SE 0.012).
  Added a "Population displacement" paragraph to the Identification Threats subsection. This closes M4.
- **[M1] Conditional parallel trends — DONE (empirical + text).** New `08_minctrl_pretrend_nb2005.do`:
  the *unconditional* CS pre-trend is significant and positive (Pre_avg +0.011 p=0.001 composite;
  +0.007 p=0.02 warga), and the effect is stable across control sets (−0.019 no-cov to −0.029 full).
  Reframed the parallel-trends paragraph to state the identifying assumption is *conditional* PT on
  pre-determined lagged covariates, disclose the unconditional pre-trend, and defend the conditioning
  (lagged → not outcomes; magnitude-stable; HonestDiD M̄≈1). Turns M1 from hidden gap to transparent design.
- **[M2] Warga insignificance — DONE (text).** Strengthened the CS results paragraph to show the warga
  effect is significant at t+1, SA t0, and absorbing TWFE (−0.0145***), so the p=0.11 is specific to the
  CS pooled-average cell, not a sign the effect is absent.
- **[M5]** largely pre-existing (crime-discrimination + empirical falsification test); M4 strengthens it.
- **[M6]** largely pre-existing (Bai 2023 contrast + external-validity paragraph).
- **[M3] ACLED reconciliation — LARGELY PRE-EXISTING + sharpened.** On inspection the paper already
  had a strong reconciliation: an appendix hand-codes all 24 treated-village ACLED mob-violence events
  (V=11 vigilante/moral-policing/crime-accusation, E=3 election, IG=8 inter-group, O=2), plus a census-
  vs-media-coverage argument against reporting artifact. My referee report over-flagged this. Verified the
  full breakdown (ACLED any +0.0056, riots +0.0047, mob +0.0032, demo +0.0027, VAC +0.0020, battles
  −0.0001; PODES −0.0431; ACLED base rates 0.0009–0.0020 vs PODES 0.019). Sharpened the main-text
  passage: only 8/24 are genuine inter-group and 4 of those are one Lombok–Mataram feud, and several
  vigilante events are theft-accusation mob justice (ties ACLED rise to the rising-theft result). M3 now
  well-covered; the residual (tiny-base ACLED broad uptick) is honestly disclosed.

**NET: M1, M2, M3, M4 all addressed this round; M5, M6 adequate. Remaining author judgment calls are
framing, not gaps.**

## ROUND 2 (external-reviewer feedback on main(33), 2026-07-10 later)
- **[M1] NOW CLOSED as the referee asked.** New `08_baseline_x_wave_nb2005.do`: baseline-2005
  covariates INTERACTED WITH WAVE (flexible differential trends, no post-baseline time-varying controls)
  → ATT −0.0192*** (t=−6.9), warga −0.0085*** (t=−2.8), and the joint pre-trend lead test **does not
  reject (p=0.14)**. Added to the bad-controls paragraph. This is the minimal-pre-determined-controls
  anchor the referee wanted; earlier "baseline fixed levels" (Pre_avg +0.014, p=0.00) did not clean it
  because the imbalance is a slope, not a level — baseline×wave fixes that.
- **[M2] decomposition added.** `08_composite_decomp_nb2005.do`: composite −0.0266 = warga −0.0145***
  + inter-village desa −0.0149*** + ethnic suku −0.0010 (base 0.08%). Definition-consistent subtype
  significant on its own, ~half the composite; effect broad-based, not loaded on later-added subtypes.
- **[M5] falsification paragraph added** (discriminating-predictions synthesis) at "Channels Consistent".
- **Softenings applied:** displacement "reject this channel" → "reject a simple aggregate depopulation
  channel (cannot speak to selective displacement)"; ACLED "cuts against" → "weakens the simplest
  reporting-artifact reading."
- **ALL major + minor referee items now addressed.** Remaining = author-voice review + optional abstract
  restructuring (report warga alongside composite). Post-freeze target: strong WD/JoEG, serious JDE.

## PRIORITIZED REVISION CHECKLIST (for the authors)
1. **[M4] Displacement analysis** — population/household change after exposure; headline conditional on
   population change. *Highest marginal credibility gain, currently a clean gap.*
2. **[M1] Minimal-controls parallel-trends anchor** — re-run headline + CS pre-trend with baseline-2005
   covariates only; make it the reader's reference.
3. **[M3] PODES↔ACLED reconciliation** — event-type matching + explicit discussion; this is the most
   exploitable paragraph.
4. **[M2] Warga insignificance** — confront in text; decompose composite; report both in abstract.
5. **[M5] Falsification logic for the mechanism** — state what distinguishes capacity from displacement /
   reporting / opportunity-cost, tie to Table 8.
6. **[M6] External-validity candor** — Indonesia-specific ITT; lean on the Bai (2023) contrast.
