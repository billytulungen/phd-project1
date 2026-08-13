# Gate 8 — Adversarial Referee Report and Adjudication

**Date** 2026-08-13
**Referee** independent read-only review of Gates 1–5, instructed to find reasons to reject
**Adjudication** by the audit author, after re-running the contested tests

The referee found **six errors in this audit**, three of which materially change its
conclusions. Those are corrected in the source documents and listed at the end. What follows
is each issue, the referee's charge, and my adjudication.

---

## FATAL-1 — The within-earthquake design relocates the confounding rather than removing it

**Charge.** Within a footprint, MMI is a deterministic smooth function of epicentral
distance, depth, directivity and site amplification. Worse than the audit acknowledged:
ShakeMap site amplification in Indonesia is imputed from **Vs30 proxied by topographic
slope**, so the treatment variable is partly *constructed from* terrain covariates rather
than measured independently of them. High-MMI villages are systematically closer to
epicentres, on alluvial basins and coastal plains — denser, more urbanised, more
market-integrated. Stack × village fixed effects absorb levels, not trends, and the event
window spans 9–15 calendar years.

**Adjudication: ACCEPTED as stated.** The Vs30-from-slope point is correct and is not in the
audit. It is more damaging than a generic "MMI correlates with terrain" objection, because
it means treatment and a leading confounder share a construction input.

The referee also correctly notes that the audit *nominated* the resolving test —
conditioning the dose gradient on epicentral distance (`03_identification_designs.md`) — and
that **no do-file in the repository implements it**. Neither does a within-footprint
covariate-balance table exist, nor kecamatan × stack fixed effects.

**Status: the primary design is provisional until F-D1 below is run.**

---

## FATAL-2 — The lead placebo was misread in the audit's own favour

**Charge.** Gates 3 and 5 claimed "the leads are positive, so confounding would attenuate
rather than manufacture the negative result". That is false for the focal outcome: for
`conflict_desa`, `d6_f1 = −0.0087, p = 0.029` — the *near* lead is significantly **negative**,
same sign as the claimed effect and roughly 70% of its magnitude.

**Adjudication: ACCEPTED. This is the most serious error in the audit and it was mine.**

Corrected in `03_identification_designs.md` and `05_preferred_design.md`. The correct reading
is that the leads reject in **both directions** — positive at 12–24 months ahead, negative at
0–12 months ahead for the focal outcome — so the joint rejection is not a one-sided
attenuation story. Villages about to be shaken within a year already report less
village-versus-village conflict.

**Charge, part two: the test was irreproducible.** No do-file or log containing `d6_f1` /
`d6_f2` existed anywhere in the repository; the numbers lived only in a markdown file.

**Adjudication: ACCEPTED and FIXED.** Committed as
`1. dofiles/diagnostics/zz_build_lead_exposure.py` and
`1. dofiles/diagnostics/zz_lead_placebo_panel.do`, with
`2. log/zz_lead_placebo_panel.log` and `5. output/tables/tab_lead_placebo_panel.csv`
(56 rows). Re-run clean, zero `r(NNN)` errors.

**Charge, part three: the rejection may be mechanical** — lead and lag exposure are
correlated through Sumatran aftershock sequences, so `d6_f2 = 1` today predicts `d6_wk = 1`
in adjacent waves.

**Adjudication: TESTED AND REJECTED.** Restricting to village-waves with no exposure in any
of w0–w3 makes the failure *stronger*, not weaker:

| outcome | d6_f2 | d6_f1 | joint |
|---|---|---|---|
| conflict_gate | +0.0119 (0.030) | −0.0036 (0.549) | 0.080 |
| conflict_intergroup | +0.0155 (0.003) | −0.0035 (0.540) | **0.0088** |
| conflict_desa | +0.0121 (0.007) | **−0.0095 (0.030)** | **0.0027** |
| conflict_warga | +0.0076 (0.071) | +0.0003 (0.941) | 0.196 |

Dropping wave 2021 also leaves the focal rejection intact (joint p = 0.0047). The 6%
zero-filled merge remains untested and stays as OQ-010.

**A finding the referee did not have.** Dropping wave 2021 collapses the gate's w2
coefficient from −0.0187 to **−0.0030 (p = 0.500)**, confirming the pandemic cell drove it —
but `conflict_desa`'s w2 survives at **−0.0103 (p = 0.002)**. The focal outcome is *not*
purely a COVID artefact. And `conflict_warga`, the series that should be null on the
paper's own theory, has leads that never reject. Both patterns are in the design's favour
and belong in the record alongside the failures.

---

## FATAL-3 — The reported effect is below its own MDE, and the numbers do not reconcile

**Charge.** Gate 4's MDE arithmetic (estimate −0.0123, SE 0.0056) matches no logged run.
Verified values are −0.0135 with **WCB p = 0.056** (pooled DiD) and −0.0142, p = 0.095
(bal14 rel = 0). Under the design's own authoritative inference, **the focal outcome is not
significant at 5% in any sample**. The one specification reaching p < 0.05
(`conflict_gate` bal14, −0.0226, p = 0.041) is on a subsample chosen after inspecting
results.

**Adjudication: PARTIALLY ACCEPTED.** The −0.0123 (0.0056) figure is the *event-study
rel = +1* coefficient recorded in prior project notes, a different object from the pooled
DiD the referee checked, so it is not necessarily fabricated. But the referee's underlying
demand is correct and unanswerable as things stand: **every number in Gate 4 must be
reconciled to a named log**, and Gate 4 did not do that. The MDE statement is retained but
flagged as pending reconciliation.

The substantive point stands and is not softened: a design whose focal estimate sits at
WCB p ≈ 0.056–0.062, below its own minimum detectable effect, has a magnitude subject to
Type-M exaggeration and cannot carry an affirmative headline.

---

## FATAL-4 — The outcome instrument is treated, and the best independent check points the wrong way

**Charge.** Every element of the identification premium claimed for the within-earthquake
design — same shock, same wave, same region — sharpens a comparison *of reports across the
damage boundary*, which is exactly where the reporting channel lives. The defences have
weakened, not strengthened: theft collapsed from +0.061\*\*\* under the retired design to
+0.031 (p = 0.34) within footprint; `gotong_high` and `siskam_build` move *with* conflict,
which reporting also predicts; and ACLED's intervals **exclude a proportionally equivalent
decline** on the same nine shocks where PODES gives −0.0238 (p = 0.032).

Critically: **Gate 5's "Must disclose" list omits the ACLED contradiction.**

**Adjudication: ACCEPTED.** The omission is a real fault in Gate 5 and the referee is right
that it is the kind of omission a referee finds. Added to the disclosure list.

I do not accept "fatal" without qualification. ACLED at a 0.26% base captures news-worthy
riots; PODES at 1.88% captures village-head-reported brawls. The rejection rests on
**proportional equivalence, which is an assumption, not a fact**. But the burden is on the
author, and it has not been discharged.

---

## FATAL-5 — Effective independent shocks are closer to 5–8 than to 14

**Charge.** In bal14 the treated mass is roughly 2,245 villages, of which **Pidie Jaya alone
is 1,092 (49%)** — an Aceh shock on the Sumatran system — and the six shocks first observed
in wave 2021 supply **832 (37%)**, all measured in the COVID window at 19–33 months. Gate 3
rejected Design B *because* its coefficient loaded on wave 2021; Gate 5 then adopted a
sample loading a third of its treated mass on the same wave and called the pandemic
"differenced out by construction". Stack × wave fixed effects absorb the common pandemic
level within footprint, not the interaction of pandemic restrictions and aid with damage
intensity.

**Adjudication: ACCEPTED, and this is the sharpest catch in the report.** The audit applied
OQ-004 to Design B and waived it for Design D without saying so. Two further points are also
correct and were missing: **villages in overlapping footprints appear in multiple stacks**,
so shock clusters share units and are not independent; and D-004's drop-Aceh comfort belongs
to the retired design and does not transfer — D-004 has been amended.

Leave-one-shock-out, which Gate 3 itself calls "mandatory", is **not implemented anywhere**.

---

## MAJOR — Items the audit missed entirely

| issue | adjudication |
|---|---|
| **SUTVA inside the footprint.** Controls are by construction the nearest neighbours of treated villages; displaced households, aid logistics and reconstruction labour cross the MMI VI contour. Positive spillover onto controls mechanically manufactures a negative within-footprint DiD. The project's own spillover work found episodic spillovers positive and decaying only by ~100 km, while controls sit within tens of km. | **ACCEPTED.** Covered in Gate 6 §4 but absent from Gates 3 and 5 as a threat to Design D. Elevated. |
| **Treatment is a bundle.** MMI ≥ VI villages differentially receive BNPB/NGO aid, cash-for-work and reconstruction. The estimand is "damage plus the state's response to damage", which reverses the policy reading — it may be the aid, not the earthquake, reducing conflict. | **ACCEPTED. Never discussed anywhere in the project.** This changes the interpretation of the headline, not just its precision. |
| **bal14 retains contemporaneous stacks.** Kawalu (horizon 0.0–4.5) and Poso (0.0–11.1) have recall windows opening *before* the shock — the exact defect for which Gate 2 rejected E2. Applied to Design B, waived for Design D. | **ACCEPTED.** Trivially fixable and confirmed against the audit's own horizon table. |
| **Aftershock contamination.** Aftershock exposure is mechanically increasing in mainshock MMI, so treated villages are re-shaken during the outcome window. | ACCEPTED, minor-to-major. |
| **Gate 5's scoring is a confession.** Design D scores 2/5 on support/power and 2/5 on inference feasibility and wins anyway. | **PARTIALLY ACCEPTED.** Identification credibility is lexically prior to power — a well-powered confounded design is not preferable. But the referee is right that the total-score presentation obscured this and invited exactly the objection. |
| **Garden of forking paths.** Sample, outcome, window and balance rule were each conditioned on realised estimates from the data that will produce the final p-value. Honest disclosure does not repair size distortion. `conflict_desa` was crowned focal from a decomposition on the same data; Gate 5's prohibition on switching outcomes is retroactive. | **ACCEPTED.** The only real remedy is a pre-specified addendum fixing outcome, sample and specification before the remaining tests are run. |

---

## Verdict

**Referee: REJECT** at JDE/JPubE/EJ tier; a reframed measurement-plus-bounded-estimate paper
could be a major revision at World Development.

**Binding reason (referee's words, adjudicated as correct):** the focal estimate is
statistically indistinguishable from zero under the design's own authoritative inference
(WCB p = 0.056–0.062; HonestDiD fails to exclude zero at M̄ = 0 on the preferred sample),
while the leading alternative explanation — reporting disruption at a damage boundary that
*is* the treatment boundary — remains open and is weakly supported by the only independent
outcome.

**My adjudication of the verdict.** I accept it for the paper as currently framed. I do not
accept that no paper exists. The referee's own constructive suggestion is the right one and
is stronger than it gives itself credit for: the genuinely novel and defensible contribution
in this repository is **a measurement paper on why retrospective village-census conflict
panels cannot identify disaster–conflict estimands** — 31.6% time coverage, a 0–36 month
horizon set by the accident of the survey calendar, a "lag" that is two-thirds
contemporaneous, an outcome instrument inside the treatment boundary, and a lead placebo
that rejects — with the within-earthquake estimate presented as a bounded illustration
rather than a headline.

That paper is publishable, is not currently written by anyone, and every fact it needs is
already established in Gates 1–4.

---

## Errors in this audit, corrected

| # | error | where | status |
|---|---|---|---|
| 1 | "The leads are positive" — false for the focal outcome (`conflict_desa` `d6_f1` = −0.0087, p = 0.029) | 03 §Design B, 05 §Rejected | **corrected** |
| 2 | Gate 4's −0.0123 / SE 0.0056 not reconciled to a named log | 04 §5 | **flagged as pending** |
| 3 | Lead placebo had no committed script or log | — | **fixed**: two scripts, log, 56-row table |
| 4 | D-004 drop-Aceh robustness quoted from the retired design | DECISIONS D-004 | **amended** |
| 5 | Gate 5 "Must disclose" omitted the ACLED contradiction | 05 | **to add** |
| 6 | OQ-004 (wave-2021 confound) applied to Design B, silently waived for Design D | 03, 05 | **to add** |

## New open questions arising

- **OQ-011** Leave-one-shock-out, especially minus Pidie Jaya and minus the 2021-wave stacks. Declared mandatory, never implemented.
- **OQ-012** Does the dose gradient survive conditioning on epicentral distance? The audit's own nominated falsifier, unimplemented.
- **OQ-013** Cross-stack dependence: villages in overlapping footprints appear in multiple stacks, so shock clusters share units.
- **OQ-014** Is the estimand "damage" or "damage plus disaster response"? Untouched by the project.
- **OQ-015** Drop the contemporaneous stacks (Kawalu, Poso) from bal14, whose recall windows open before their shock.
