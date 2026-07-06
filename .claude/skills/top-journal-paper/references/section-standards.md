# Section-by-Section Top-Journal Standards

Rubric for diagnosing and drafting each section. Sources: Bellemare, *Doing
Economics* (2022) ch. 2; Keith Head's introduction formula; Shapiro's "Four
Steps to an Applied Micro Paper"; Cochrane's writing notes; standing project
rules in CLAUDE.md §9. Each item is a PASS/FAIL check in Step 2 of the skill.

---

## Title

- [ ] Signals question or finding, not just topic ("X and Y in Z" is weak;
      a title that carries the design or result is stronger).
- [ ] No colon-cuteness that obscures content; subtitle (if any) carries the
      setting and data.
- [ ] Searchable: contains the words a literature search would use.

## Abstract (100–150 words for top-5; ≤ 200 elsewhere)

- [ ] Sentence 1–2: question and setting. No literature review.
- [ ] States the identification strategy in one clause ("using quasi-random
      variation in ...").
- [ ] States the main result WITH magnitude and benchmark.
- [ ] One sentence on mechanism/interpretation, calibrated to what is tested.
- [ ] No implementation detail (option names, estimator flags, sample-code
      jargon).
- [ ] No "we discuss implications" filler; say what the implication is.

## Introduction (the make-or-break section; ~4–6 paragraphs + contributions)

Follow the Head formula, adapted to the author's style guide:

1. **Hook (para 1):** why the question matters economically. Real stakes,
   not "X has received growing attention."
2. **Question + setting (para 1–2):** the one central question, stated
   plainly. The setting introduced only insofar as it serves the question.
3. **What we do (para 2–3):** design, data, identifying variation in 3–5
   sentences. A reader must be able to referee the design from this
   paragraph alone.
4. **What we find (para 3–4):** main result with magnitude and baseline
   benchmark, THEN key robustness in one or two sentences, THEN mechanism
   evidence in plain language. The main result must appear by roughly the
   third paragraph. Never bury it after the literature.
5. **Why it is interesting / value added:** if the result is surprising
   (e.g., a negative effect where theory predicts positive), explain here
   why that is economically informative, not awkward.
6. **Contributions (explicit enumeration, author's construction):** "this
   paper contributes to [literature] in two/three senses. First and
   foremost, ... Second, ... Finally, ..." Each contribution is framed as
   economics (identification, mechanism, external validity, theory) — not
   "new data" or "new context" alone. Cite the 2–4 closest papers per
   contribution and state what remains unknown that this paper answers.
7. **Scope disclaimer** where needed: "It is important to highlight,
   though, that this study does not attempt to ..."
8. **Roadmap:** one flowing paragraph ("The remainder of the paper is
   organized as follows. Section 2 ..., and Section 6 concludes.").

Checks:
- [ ] Main result + magnitude by paragraph ~3.
- [ ] Literature as contribution story, not annotated bibliography.
- [ ] No paragraph that could be deleted without losing the argument.
- [ ] Identification strategy stated early enough to be refereed.

## Conceptual / Theoretical Framework

- [ ] Generates the exact testable prediction(s) estimated later — a
      one-to-one map from prediction to table.
- [ ] Every channel is labeled: tested / countervailing / acknowledged as
      untested (with the data reason).
- [ ] Verbal framework preferred over a weak formal model; a model appears
      only if it disciplines the empirics.
- [ ] For a surprising sign: the framework states the competing channels
      and what pattern in the data would distinguish them.

## Data and Descriptive Statistics

Answer the skeptical reader's questions BEFORE they ask:

- [ ] Source, provider, coverage, unit of observation, sampling design.
- [ ] Merge procedure and match rates (verified numbers).
- [ ] Sample restrictions with counts at each step (a sample-construction
      flow, in text or appendix table).
- [ ] Missing data and attrition: how much, whether differential.
- [ ] Every key proxy justified: concept measured, why credible, what it
      misses, direction of likely measurement-error bias.
- [ ] Timing subtleties disclosed (e.g., wave label vs field year).
- [ ] Only variables actually used in paper or appendix are introduced.
- [ ] Descriptives table interpreted in text (what the baseline mean of the
      outcome is and why it matters for magnitudes later).

## Empirical Framework

- [ ] Estimating equation in LaTeX with every symbol defined once.
- [ ] Estimand named (ITT, ATT, ...) and linked to the design.
- [ ] Fixed effects, clustering, and their justification stated.
- [ ] Identifying assumption stated in words AND what evidence supports it
      (pre-trends, exogeneity argument, no-anticipation).
- [ ] For staggered designs: TWFE and heterogeneity-robust estimator both
      reported, per project rule.
- [ ] Threats acknowledged with a pointer to where each is addressed.

## Results and Discussion

- [ ] Every headline coefficient interpreted: magnitude, % of baseline
      mean, comparison to a literature benchmark.
- [ ] Statistical vs economic significance distinguished.
- [ ] Weak/insignificant results disclosed plainly in-line ("despite its
      statistical insignificance"), never hidden.
- [ ] Table ↔ text consistency: every number in text matches the table
      exactly (delegate to results-table-auditor for full-scope passes).
- [ ] No result in text that is not in a table/figure, and no table without
      a discussion sentence.

## Mechanisms

- [ ] Each mechanism tied to the theory-of-change prediction and to timing.
- [ ] Classification respected: only "main mechanism" variables are
      presented as tested; appendix/validation/literature-only stay in
      their lane.
- [ ] Phrased as "evidence consistent with channel X," not mediation,
      unless the design justifies mediation.
- [ ] Ambiguous or countervailing mechanism results stated explicitly.

## Robustness

- [ ] Every robustness table answers a named threat to identification or
      interpretation; decorative robustness is cut or moved to appendix.
- [ ] Order follows the threat hierarchy (pre-trends → specification →
      measurement → inference → outcome source → placebo/SUTVA).
- [ ] One summarizing paragraph: what survives, what is sensitive, and what
      the reader should conclude.

## Conclusion

- [ ] Restates the finding in fresh language (not copy-pasted abstract).
- [ ] Implications bounded by the design's external validity.
- [ ] One or two concrete next steps.
- [ ] No new results, no policy overclaim.

---

## Cross-Cutting Prose Standards (every section)

- Active voice, present tense for the paper's own actions ("we estimate",
  "Table 3 reports").
- One idea per paragraph; topic sentence carries the point (a reader
  skimming only first sentences should get the whole argument).
- Sentences ≤ ~45 words; break longer ones.
- Causal verbs only for identified estimates; "consistent with" for
  mechanisms; associations phrased as associations.
- Numbers in prose: two or three significant digits, always with units and
  a benchmark.
- Footnotes for genuinely optional material only; if it matters, it goes in
  the text.
- NO em-dashes in prose (project style guide); en-dashes for ranges only.

## Common Referee Objections to Pre-Empt (check before scoring)

1. "The effect could be driven by [obvious confounder]" — is it addressed
   by design, control, or explicit robustness?
2. "Magnitude is implausibly large/small" — is it benchmarked?
3. "Mechanism section is speculative" — is every claim in its feasibility
   lane?
4. "Standard errors" — is the clustering level defended and an alternative
   shown?
5. "Why this sample/threshold?" — is every restriction justified and varied
   in robustness?
6. "The contribution is incremental" — does the intro state precisely what
   was unknown before this paper?
