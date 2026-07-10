# Round-4 Final Read — Paper 1
**"Motive Without Mobilization: Earthquakes, Economic Stress, and Communal Conflict in Indonesia"**
Editor + referee, top field journal. Date: 2026-07-10 (round 4). All numbers verified via live Stata.

## Honest framing
After three revision rounds the paper has closed the standard referee agenda (conditional PT anchored on
baseline×wave, displacement, ACLED coding, composite decomposition, general-lesson framing, freeze fixes).
This is not another long list of major concerns — the paper does not warrant one. It is a penultimate read:
the few subtle things that would still make a top-field editor pause, each with a concrete, mostly-quick fix.
Publication read at the end.

**Decision: Minor revision.** None of the below is fatal; F3 is the one worth acting on before submission.

---

## F3 (act on this) — the monitoring channel is invoked but the village data move against it
**Finding.** The paper's thesis includes a rising-monitoring / "monitoring-evasion" input (abstract, title,
§3, §7: "a surge of monitoring and state presence: military, police, emergency teams"). But run the state-
presence proxies as outcomes of absorbing exposure and the durable, village-level one moves the *wrong* way:
- **Police posts fall: −0.017*** (t = −4.6)**, base 0.13.
- Health centers rise (+0.023***, aid/reconstruction); primary schools fall (−0.210***, damage);
  electricity roughly flat.

So the permanent village-level state-presence proxy (police) *declines* after the shock. The "surge" the
paper invokes is external and temporary (military, NGOs, emergency teams) and is **not observed in PODES**.
A referee who runs this — and the crime-discrimination framing invites exactly this kind of same-form check —
will find the one measurable monitoring proxy contradicting the monitoring narrative.

**Why this is not damaging if handled honestly.** The result is fully consistent with the paper's *core*
mechanism, which is capacity disruption (contact, mobilization), directly supported by the signal-strength
decline (−3.1 pp). The ×Police heterogeneity that the paper reports uses *pre-treatment* police presence as a
moderator, so "the effect is larger where baseline state capacity is higher" is about *pre-existing* capacity,
not a post-shock surge — the two facts are consistent, and together they say the monitoring channel operates
through capacity that was *already there*, not through new village policing.

**Solution (quick).**
1. Disclose the police-falls result (one sentence + an appendix row alongside the other covariate-as-outcome
   estimates you already run).
2. Reframe the monitoring language: the durable village-level state presence does not rise (police falls); the
   post-disaster monitoring that matters is (a) *pre-existing* capacity, which the ×Police heterogeneity
   identifies, and (b) a temporary external surge PODES does not observe. Lean the thesis on the two
   well-measured inputs (contact, mobilization) and present monitoring as the more tentative, indirect one.
3. Soften the abstract/§3/§7 "surge of monitoring and state presence" to avoid implying a measured
   village-level increase.

This turns a lurking contradiction into a disclosed, correctly-scoped claim, and it costs almost nothing
because contact/mobilization already carry the mechanism.

---

## F1 (worth one paragraph) — defend the magnitude before a referee calls it "too large"
A 60 percent reduction in communal conflict from a single earthquake will read as implausibly large to a
first-time reader. The paper has the pieces (ITT among ever-treated; 4.8% conflict-prone base; the "2-in-5
over a decade" translation) but never confronts the size head-on.
**Solution.** Add one benchmarking paragraph: the estimand is an ITT for an already conflict-prone population
(treated base twice the pooled rate), the outcome is a *reported-incidence* indicator not a count, and the
effect is of the same order as, e.g., the mobile-signal and contact margins it works through. State plainly
that the level change (−2.9 pp) is small even though the proportional change is large, so the headline is a
statement about a rare outcome, not a claim that earthquakes end communal conflict.

## F2 (one sentence) — name the estimand's population
Earthquakes strike the denser, more conflict-prone parts of the hazard zone (the +4% population pre-trend and
the 4.8% vs 2.6% base gap both say this). The estimand is therefore a LATE-like parameter for conflict-prone
seismic villages, not a general village effect. Say so once, in the results or conclusion, so the reader does
not over-generalize.

## F4 (optional) — the theory model
Still sits between formal and verbal. If a theory-minded referee is assigned, they will ask what quantitative
restriction the production function delivers beyond signs. Either derive one tested comparative static or, per
the paper's own Bellemare-based style, present it explicitly as a verbal organizing device. Not blocking.

---

## Holistic read and publication recommendation
The paper hangs together: one question, one clean design, a genuinely novel discriminating test, a general
lesson that organizes a contradictory literature, and a robustness program that is now curated-enough to be
persuasive rather than anxious. The writing is strong. The remaining risks are (F3) one over-stated channel,
(F1) an unbenchmarked headline magnitude, and (length) a manuscript still ~40% over a World-Development budget.

- **World Development / JoEG:** submit after F1+F3 and the length cut. Strong candidate.
- **JDE:** realistic R&R; expect a referee to press F3 and the estimand's external validity.
- **AEJ:Applied / REStat:** would need the theory to earn its place (F4) and a tighter, shorter manuscript.

**Bottom line:** the science is done. What remains is (1) the F3 monitoring reframe (do before submission),
(2) a magnitude-benchmark paragraph, (3) the length cut per the cut-map. After those, freeze and submit.
