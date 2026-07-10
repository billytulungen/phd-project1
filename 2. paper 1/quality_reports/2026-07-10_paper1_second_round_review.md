# Second-Round Editor + Referee Report — Paper 1
**"Motive Without Mobilization: Earthquakes, Economic Stress, and Communal Conflict in Indonesia"**
Reviewed as: top field journal (JDE / World Development / JoEG). Date: 2026-07-10 (round 2).
This report assumes the first-round revision (M1–M6, addressed in the companion report) is in the draft.

---

## EDITOR'S DECISION (ROUND 2)

**Recommendation: Minor-to-Major revision — the remaining work is exposition and framing, not empirics.**

The first-round identification agenda is now convincingly closed. Conditional parallel trends are
anchored on a minimal, uncontroversially pre-determined specification (baseline-2005 covariates ×
wave, no time-varying controls: ATT −0.019***, joint pre-trend p = 0.14); displacement is ruled out
directly (population rises, effect survives conditioning on it); the PODES/ACLED tension is resolved by
event-level coding; and the composite is decomposed to show the effect is broad-based, not loaded on
post-2008 subtypes. As an identification paper it is now at field standard.

Two things still separate it from a top-field *accept*, and neither is about credibility:

1. **It is too long and over-robustified for a field journal.** 18,000+ words, 13 main-text
   exhibits, 16 appendix sections. World Development caps around 10,000 words; JDE/JoEG expect a
   disciplined 40–55 pages. The draft currently reads as a dissertation chapter, not a journal article.
2. **It under-claims its own contribution.** The deepest result is not "earthquakes reduce conflict
   in Indonesia" but a general lesson about *when* a shock to a place raises versus lowers collective
   violence — a lesson the paper's own framework can deliver and that the Bai (2023) opposite-sign
   contrast sets up perfectly. That lesson is currently buried.

Fix these and this is a clear World Development / JoEG accept and a serious JDE candidate.

---

## DEEP CONCERNS AND SOLUTIONS

### D1. Length and exposition discipline — FIRST-ORDER
**Problem.** 18,186 detex words; 13 tables/figures in the main text (field norm is 6–8); the
"Threats to Identification and Robustness" section alone runs ~300 lines. An editor deciding whether
to send this out will see a 92-page PDF and hesitate before the science is even judged. Length is now
the single biggest barrier to a *top-field* outcome, and it directly violates the stated
World-Development target (≤10k words).

**Solution (concrete).**
- Cut the main text by ~30%. Target: intro + framework + data + empirics + results + a *compressed*
  threats section + mechanisms + conclusion in ≤10k words.
- Keep ~6 main exhibits: (1) descriptives/balance, (2) primary CS table, (3) estimator comparison,
  (4) event study, (5) crime-discrimination table, (6) one mechanism table. Move cluster, MMI-threshold,
  LOCO/LOEO, SNPK, ACLED, dCdH-detail, dropAceh to the appendix.
- Convert the robustness section to a one-paragraph **inventory**: each check gets one sentence stating
  the threat it answers and the appendix table, not a full in-text exposition.
- The 16 appendix sections can be consolidated to ~8.

### D2. Claim the general lesson — HIGHEST INTELLECTUAL VALUE
**Problem.** The paper reports an Indonesia-specific negative effect; Bai (2023, *EJ*) reports a
positive one in historical China. The reader is left with two facts and no organizing principle. But
the paper's own C/M/S-versus-G framework *is* the organizing principle: the sign of the net effect
depends on whether a shock binds harder on the capacity inputs (contact, mobilization, monitoring-
evasion) or on the motive input (grievance/legitimacy). The paper never states this as its thesis.

**Solution.** Elevate one paragraph (intro + conclusion) that states the general condition: a shock
lowers collective violence where it degrades the capacity to organize it faster than it raises the
motive, and raises it where the reverse holds (as when a shock is a coordination/legitimacy focal
point, per Bai). Frame the contribution as *identifying the production inputs of collective violence*
— transferable well beyond earthquakes — rather than as a disaster-policy finding. This is what moves
the paper from "a good reduced-form paper" to "a paper economists cite for the mechanism."

### D3. Robustness curation — reduces both length and "robustness theater"
**Problem.** The sheer number of checks can read as insecurity, and a hostile referee will note that
with ~20 checks some pass by chance. More important, volume ≠ persuasion.
**Solution.** Lead with the four checks that answer genuine threats — the baseline×wave PT anchor,
crime-discrimination, displacement, HonestDiD — and demote the rest to a curated inventory. State
once that the robustness program is deliberately broad because the sign is surprising, so the reader
knows the volume is a feature, not anxiety.

### D4. The theoretical model: make it earn its place, or make it verbal
**Problem.** The "production function for collective violence" currently sits between a formal model
and a verbal framework. If it does not generate a quantitative restriction that is tested, it is
decorative, and a theory-minded referee will say so. (The paper's own Bellemare-based style guide
prefers a clear verbal framework to a weak formal one.)
**Solution.** Either (a) derive one comparative-static prediction with a testable magnitude (e.g., the
threshold intensity at which the capacity effect dominates), or (b) present the framework explicitly as
a verbal organizing device and drop the production-function formalism to an appendix. Option (b) is
lighter and honest and is likely the better fit here.

### D5. Effective number of experiments / inference
**Problem.** Identification comes from six cohorts dominated by a handful of large events (Aceh 2004,
Padang 2009, Lombok/Palu 2018). The *effective* number of natural experiments is small, which a referee
will note even though the analytic SEs look tight.
**Solution.** Mostly handled (LOEO shows no single event drives it; randomization inference p<0.0005).
Add one sentence naming the effective-experiment concern and pointing to RI + LOEO as the inference
anchor rather than the analytic SEs.

### D6. Minor but worth doing
- **Abstract.** Report the definition-consistent *warga* estimate alongside the composite, so the
  headline does not rest on the composite alone (pre-empts the M2 objection at first read).
- **Sample estimand.** One sentence: the estimand is an ITT for villages in medium/high seismic-hazard
  zones, the policy-relevant population for earthquake exposure; do not generalize to non-hazard areas.
- **Persistence claim.** "Persists for over a decade" leans on few post-periods for the early cohorts;
  soften to "we find no decay over the observed horizon, which for the earliest cohorts spans a decade."
- **Multiple testing.** For the mechanism/heterogeneity battery, note you do not correct for multiple
  testing and therefore treat individually marginal interactions as suggestive.

---

## WHAT I WOULD NOT DO
- Do not add new data (Susenas, IFLS) now; the paper is already input-rich.
- Do not add more robustness; the marginal check lowers, not raises, credibility at this point.
- Do not expand the theory; discipline it.
- Do not lengthen the ACLED or SNPK sections; they are already appendix-appropriate.

## BOTTOM LINE
Round 1 made the paper *credible*. Round 2 is about making it *publishable at length and pitched at the
right altitude*. The binding constraints are now (D1) a ~30% cut and (D2) claiming the general lesson.
Both are within reach and neither requires new estimation. Post-round-2 target: strong WD/JoEG accept,
serious JDE R&R.
