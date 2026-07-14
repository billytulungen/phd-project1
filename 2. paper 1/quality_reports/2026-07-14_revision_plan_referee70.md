# Revision Plan — Paper 1, responding to the main(70) referee report
Date: 2026-07-14
Basis: full Fable cross-check of the referee report against current main.tex (117pp)
+ verified logs. Referee verdict: "major revision before submission; project worth
continuing." Target after revision: JDE (natural), World Development (near-ready).

Legend: [DONE] verified complete · [OPEN] not yet done · [DECIDE] author framing call
Effort: S (<1 day) · M (1–3 days) · L (>3 days / new data)
Impact: how much it moves the paper toward JDE.

================================================================================
TIER 0 — ALREADY DONE THIS SESSION (do not redo; Fable-verified)
================================================================================
- [DONE] §8 mean-reversion / prior-conflict reframe (P4): hazard decomp removed;
  matched null +0.003 (p=0.07); prior arm −0.018 (p=0.32) disclosed imprecise.
- [DONE] §4B pre-trend language ("not a perfectly clean visual pass"; both leads shown).
- [DONE] §5B persistence hedged ("no evidence of reversal", not "persists a decade").
- [DONE] §11 PGA disclosed; composition multiple-testing (P9 WY+BH).
- [DONE] Event-level inference DISCLOSED (abstract/intro/Table/Taking Stock/Conclusion).
- [DONE] §10e Conley — referee MISREAD; text already attributes Conley to absorbing TWFE.
- [DONE] 16 quick corrections (11 + 5 residuals): 25%-CI mislabel, decade-calc cut,
  precise-nulls→hedged (incl. appendix note), LOCO contradiction (main+appendix+Taking
  Stock+caption), abstract/conclusion never-prior, Table 6 caption, DR-vs-PT separation
  (main+appendix), low-intensity no-controls basis (main+appendix), timing universe (39),
  Figure count bug 2,928→3,503 (dynamic; figures regenerated & re-verified =3,503).

================================================================================
TIER 1 — CONCRETE OPEN WORK, NO DECISION NEEDED (execute next)
================================================================================
1. [OPEN][S][Impact:med] KRB hazard-map vintage paragraph (referee §4D).
   Add to §3.3: state the KRB map vintage (~2010, verify from project records),
   note it postdates the 2004–09 quakes and predates 2011+ ones, and argue the
   classification is tectonic/geological (fault + soil), not realized in-sample
   damage, so the fixed hazard band is not outcome-endogenous. Cite irsyam_et_al2020.
   Collateral: none. Dependency: confirm vintage.
2. [OPEN][M][Impact:med] Moderator-family multiple testing (referee §9D).
   Extend Westfall–Young/BH (like P9) to the 5 heterogeneity interactions
   (police, road, distance, religious polarization, ethnic polarization). Either
   report corrected p/q in tab_mechanism_het, or move polarization out of a main
   table. Reuses 31/31b machinery. Collateral: may weaken a moderator's stars.
3. [OPEN][S][Impact:low-med] Outcome-definition audit across waves (referee §11):
   verify theft/robbery/assault question wording is stable 2005–2024 the same way
   conflict was checked; add a one-row note or appendix table. Data-check only.
4. [OPEN][S][Impact:low] "First earthquake" wording (referee §5A): globally rename to
   "first observed strong-shaking exposure during the ShakeMap sample period" where
   the absorbing treatment is defined. Pure wording; guards the pre-2000 history point.

================================================================================
TIER 2 — BIGGER EMPIRICAL WORK (referee's core design asks)
================================================================================
5. [OPEN][M][Impact:HIGH] Pre-trend diagnostics upgrade (referee §4B, priority 3).
   Replace reliance on Pre_avg with: joint Wald over all leads; simultaneous
   (sup-t) confidence bands; cohort- and event-specific pre-trends; pre-trends under
   event-level inference; leave-one-pre-period sensitivity. Mostly re-tabulating
   existing csdid/event-study output. Collateral: could expose a sharper pre-trend
   that needs honest framing.
6. [OPEN][L][Impact:HIGH] Strengthen the same-earthquake (matched) design
   (referee §7, priority 4). Continuous MMI or narrow bins (5–6 vs 6–7); flexible
   distance-to-epicentre + coordinate controls / event-specific spatial polynomials;
   match on full pre-outcome path; report common support; earthquake-level inference;
   event-specific dose–response. Reframe: NOT a discontinuity at VI. This is the most
   design-consequential item and the clearest JDE-mover after Susenas.
7. [OPEN][M][Impact:med] Timing by exact months since shock + repeated exposure
   (referee §5B, priority 5). Report 0–12/13–24/25–36/>36-month bins from event dates;
   censor or control for a second strong quake after first exposure; promote the
   episodic (dCdH) estimator to a substantive complement. Builds on 13d/28 timing work.
8. [OPEN][M][Impact:med, reputational] Fix PGA/PGV pipeline (referee §11, priority 8):
   correct the unit bug (values to 86g), recompute PGA→MMI via wald1999+worden2012,
   report a PGA/PGV robustness column instead of only disclosing the broken pipeline.
   GIS-heavy. Also audit ShakeMap event coverage over 2000–2024 (small-event coverage
   may rise over time → mechanical trend risk).

================================================================================
TIER 3 — AUTHOR FRAMING DECISIONS (I will not do unilaterally)
================================================================================
A. [DECIDE][Impact:HIGH] Primary estimand (referee §4A, priority 1).
   Promote event-level inference to the HEADLINE (village-weighted ATT −0.0179,
   event-bootstrap p=0.054), stating generalization is to villages hit by LARGE
   earthquakes, not the typical quake? Currently village-clustered CS is the headline
   and event-level is disclosed but secondary. Referee wants the estimand chosen
   explicitly. Collateral: the headline becomes p≈0.054 (marginal), a big presentational
   shift; abstract/intro/results/conclusion all need rewriting to match.
B. [DECIDE][Impact:HIGH] warga as co-primary (referee §6B, priority 2).
   Put composite AND definition-stable warga side by side in abstract, main table,
   and conclusion; frame composite as "broad" and warga as "definition-stable"; add a
   minimum-detectable-effect/power statement for the warga null instead of calling it
   only a power problem. Collateral: abstract must now carry a null co-primary, which
   weakens the headline but is more honest and referee-proof.

================================================================================
TIER 4 — MAJOR ADDITION (the single biggest JDE-unlocker)
================================================================================
9. [OPEN][L][Impact:HIGHEST, data-blocked] Susenas welfare/labor mechanism
   (referee §9E, priority 7). Aggregate village/kabupaten-year consumption,
   employment, wages, housing damage, social assistance. If welfare falls while
   conflict falls, the "negative economic shock yet less conflict" puzzle sharpens
   and the economic channel becomes measured, not asserted. Constrained by data
   governance (aggregate outputs only). Needs a feasibility scope first.

================================================================================
TIER 5 — STRUCTURE / LENGTH (do near the end)
================================================================================
10. [OPEN][M][Impact:med] Cut main text ~73pp → 35–45pp (referee §12, priority 10):
    move most of the robustness section to an online appendix; cut repeated caveats
    and self-referential "we are candid / honest ceiling" phrasing; make captions
    descriptive not persuasive; fix landscape-table/whitespace layout. Do this LAST
    so earlier edits don't get re-cut. NOTE: conflicts with the "completeness" brief —
    keep the long dissertation version, produce a separate condensed journal version.

================================================================================
DEPENDENCIES & SEQUENCING
================================================================================
- Decisions A and B gate the abstract/intro/conclusion rewrite; make them BEFORE Tier 5.
- Item 5 (pre-trend diagnostics) and Item 6 (matched design) feed Decision A's framing.
- Item 8 (PGA) and Item 3 (outcome audit) are independent; can run anytime.
- Item 9 (Susenas) is independent but long; start its feasibility scope in parallel.
- Length cut (10) LAST.

Suggested execution order: Tier 1 (1–4) now → Decisions A,B → Tier 2 (5,6,7) →
Susenas scope (9) → PGA (8) → length cut (10).
