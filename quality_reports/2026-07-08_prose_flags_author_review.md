# Author-Voice Review Flags — New Prose from 2026-07-07/08 JDE Session
Prepared: 2026-07-08 (inline review; proofreader agent unavailable — session limit)
Scope: the 710 added lines in main.tex between commits 02508fd and d3cf0a8
(reframed abstract/intro, eq:production, magnitude framing, placebo, clogit,
covtrends, G6-Aceh, boundary appendix, alt-MMI, ACLED appendix, external
validity, theft gap, title page).

Verification note: every number quoted in the new prose was cross-checked
against Stata logs this session. One factual error found and FIXED (item 1).
One incomplete disclosure found (item 2, author decision). All other numbers
verified consistent: 2.9pp / 4.8% / 60% / 39%→18%; OR 0.50/0.43, warga
0.56/0.47, IRR 0.53; alt-MMI −0.0187/−0.0156/−0.0182/−0.0177/−0.0167;
theft 6.1pp = 0.0608 no-controls (09_mech_fresh_firststage log) and +0.062 =
0.0622 with controls (11_export_mechanism_windowed log) — both correct, they
are different specs; ACLED 16-of-24, V=11/E=3/IG=8/O=2, half-Lombok = 4 of 8;
match rates 93.8–99.1; appendix TWFE −0.0266 = verified fresh re-run.

## Critical (factual)

1. **FIXED in place** — Data section, "Primary analysis sample" paragraph
   (main.tex ~415): described the unit as "native 2005 village boundaries" /
   "constant-boundary 2005 village". Wrong: `02_build_crosswalk_nb2005.do`
   filters `chain_crosswalk_to_2003.csv` to waves ≥ 2005 — the unit is the
   constant **2003** parent boundary in both baselines; "nb2005" refers to the
   wave window, not the boundary vintage. Figure captions ("constant 2003
   boundary") and Appendix app:boundary were already correct; the Data section
   now agrees with them. **Please re-read the corrected paragraph in your own
   voice.**

2. **Author decision — theft conditional pre-trend disclosure** (Mechanisms,
   ~line 1563): text says crime outcomes' "clean pre-trends are unconditional;
   the theft result is robust to including the standard controls (+0.062,
   p<0.001)". True, but the with-controls theft run has Pre_avg = +0.108,
   p = 0.01 (log: 11_export_mechanism_windowed_nb2005). Given the paper
   explicitly discloses the conflict outcome's conditional-vs-unconditional
   PT asymmetry, symmetric honesty suggests one added clause, e.g. "though in
   the with-controls specification the theft pre-trend is itself positive
   (+0.108, p = 0.01), which is why we treat the unconditional estimate as
   primary for crime outcomes." Your call — it is interpretation.

## Major (voice / judgment — read these passages yourself)

3. **"if, and only if" overclaim** (Conceptual framework, eq:production
   paragraph): "The same shock should therefore move theft and communal
   violence in opposite directions if, and only if, it operates through the
   capacity inputs rather than by resolving grievances." The "only if"
   direction is not derived — opposite-signed movement could arise under
   other input configurations. Suggest "if" or "when", or derive the claim.

4. **Defensive-template repetition** across Robustness: "is not an artifact
   of" (×4 variants), "is not driving the result", "is not what produces the
   finding", plus transparency-performing phrases ("we disclose rather than
   bury", "we say so plainly", "We disclose this outlier explicitly", "we
   report both rather than choosing the more favorable one") ≈ 6×. Each is
   fine alone; together they read as protesting too much. Keep ~2, restate
   the rest as plain findings.

5. **Connective density**: "rather than" ×13, "therefore" ×12 in the added
   lines. "Therefore" is in your preferred-connective list, but the density
   plus repeated "X rather than Y" contrast framing is a drafting tic. Vary
   or cut roughly half.

6. **Synonym-cycled enumeration meta-sentences**: "Three facts argue against
   this reading." / "Three considerations govern the reading." / "Three
   further caveats bound the comparison" / "two features of the cohort
   explain it". The ordinal structure is your style; the cycled verbs
   (argue/govern/bound/explain) are the tell. "Three considerations govern
   the reading" is the most stilted — consider plain "We read this pattern
   against three facts."

7. **Abstract opener + title register** (core-interpretation content):
   "Collective violence requires more than a motive: groups must also be able
   to meet, mobilize, and escape monitoring." Strong, but the m-alliteration
   triad is flourish-adjacent, and the title decision ("Motive Without
   Mobilization") was logged as reversible. Confirm both in your voice.

8. **Sentence length > 45 words** (style guide cap), worst offenders:
   - theft cohort-identification sentence (~60 words, Mechanisms ~line 1568);
   - mean-reversion "Second, the dip is not present..." (~55 words);
   - external validity "In settings where disasters displace populations
     into camps..." (~55 words).
   Break each into two.

## Minor

9. "Four results are genuinely sensitive and we say so plainly" → "Four
   results are sensitive." ("genuinely" is a hollow intensifier; "say so
   plainly" is item-4 territory.)
10. "which is itself instructive" (TWFE placebo movement) — reader-steering;
    the fact carries itself.
11. "conveys the practical scale of the effect more vividly than the
    percentage-point coefficient alone" — mildly performative; optional trim.
12. G6 paragraph: "Aceh in 2014 was less than a decade past Helsinki" —
    correct (last pre-treatment wave) but reads oddly inside a paragraph
    about a Dec-2016 earthquake; suggest "by the last pre-treatment wave
    (2014), Aceh was...".

## AI-pattern audit (detect-only) — summary

- P0 (credibility killers): none found. No chatbot artifacts, no vague
  attributions (all claims cited or log-verified), no cutoff disclaimers.
- P1 vocabulary: clean. "robust/doubly-robust/cluster-robust" appear only as
  statistical terms (exempt). Zero em-dashes in prose (style guide holds);
  en-dashes only in ranges/name pairs. No "delve/landscape/leverage/pivotal".
- P1 structure: the real findings are items 4–6 above (template repetition,
  connective density, synonym-cycled enumeration) — these are the patterns a
  referee who reads AI text daily would notice.
- P2: long-sentence uniformity in Robustness/Mechanisms (item 8); occasional
  triads beyond the G·C·M·S framework triad (which is structural and fine).

## What was NOT flagged deliberately

- Question-led transitions ("How far do the results travel?") — your
  signature construction per the style guide.
- "First and foremost... in two senses" — your signature.
- Hedged causal language throughout — correctly calibrated to the design;
  the design-identified claims ("halves the odds") are appropriately direct.
