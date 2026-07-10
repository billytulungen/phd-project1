# Length Cut-Map — Paper 1 (D1 solution)
Date: 2026-07-10. Target: main text 14,013 → ~10,000 words (World Development), a ~4,000-word cut.
Appendix (8,348 words) is fine and can absorb moved material.
Principle: **move, don't delete.** Every cut relocates content to the appendix or compresses
exposition; no result, number, or robustness check is lost. Cross-references (`\ref`, `\citep`)
survive relocation because LaTeX resolves labels globally.

Section line spans (main.tex): Intro 116–262 · Framework 263–379 · Data 380–612 ·
Empirical 613–815 · Results 816–1064 · **Threats/Robustness 1065–1369 (304 ln)** ·
**Mechanisms 1370–1886 (516 ln)** · Conclusion 1887–1987.

---

## TIER 1 — biggest, safest savings (~2,800 words)

### C1. Mechanisms §7 (516 lines) → target ~320. Save ~1,800 words.
The section is the single largest and carries several subsections whose results are null or
appendix-flavored.
- **Move "Social Capital and Post-Disaster Solidarity" (L1618–1704) to the appendix.** Its results
  are mostly null (sport_any CS −0.0134*, others n.s.) and it already has an appendix twin
  ("Social Capital: Pre-Trend-Failed Outcomes"). Keep a 2-sentence pointer in main text: the null
  is valuable because it rules out a "solidarity surge" reading (ties to the falsification paragraph).
  **Save ~700 words.**
- **Compress "Communication Infrastructure and Physical Access" (L1536–1617) by ~40%.** Keep the
  headline (signal −3.1 pp, road null) and one interpretive sentence; move the item-construction
  detail and the road-passability breakdown to the appendix note that already exists. **Save ~450 words.**
- **Compress "Suggestive Heterogeneity" (L1705–1826).** Keep Table 8 + the polarization result (both
  load-bearing); trim the per-column narration to one sentence each. **Save ~450 words.**
- Trim the crime-discrimination prose (L1382–1454) by ~15%: the argument is strong but repeats the
  "coordination-intensive vs individual" contrast several times. **Save ~200 words.**

### C2. Threats/Robustness §6 (304 lines) → target ~180. Save ~1,000 words.
Convert in-text expositions that duplicate appendix tables into an **inventory**: one sentence per
check stating the threat it answers + the appendix pointer.
- Keep in full: conditional-PT anchor (baseline×wave), displacement, HonestDiD.
- Compress to one sentence each (detail already in appendix): alternative clustering, MMI thresholds,
  Conley, LOCO/LOEO, donut/SUTVA, drop-Aceh/G6, cross-baseline. **Save ~1,000 words.**

---

## TIER 2 — move exhibits to appendix (word-neutral but declutters main text)
Keep ~6 main exhibits: descriptives/balance, primary CS table, estimator comparison, event study,
crime-discrimination table, one mechanism table. **Move to appendix** (labels/refs survive): the
alternative-clustering table, MMI-threshold table, LOCO table, SNPK table, dCdH detail table, and
the alt-outcome table. This is what the referee's "6–8 main exhibits" ask requires; it does not cut
words but removes ~5 exhibits from the main text and lets the compressed §6 prose just point to them.

---

## TIER 3 — smaller prose trims (~400 words)
- Data §3 (232 ln): the wave-calendar and crosswalk exposition can lose ~150 words to the appendix
  data note without losing any reader-facing fact.
- Empirical §4 (202 ln): the "why absorbing / why dripw" paragraphs can each drop ~1–2 sentences.
- Intro roadmap (L242–251): keep (author style), but it can be two sentences instead of a full list.

---

## SEQUENCING (recommended)
1. Author reviews the round-1/round-2 content additions first (displacement, conditional-PT,
   falsification, decomposition, general-lesson) — do not cut before these are settled.
2. Do TIER 2 (move exhibits) — mechanical, safe, immediate declutter.
3. Do C2 (robustness inventory) — largest safe prose saving.
4. Do C1 (mechanisms) — needs the most author judgment (what stays in main).
5. Recompile, re-check the word count, confirm no `\ref` breaks.

## EXPECTED RESULT
TIER 1 (~2,800) + TIER 3 (~400) ≈ 3,200 words → main text ~10,800; a further light pass on
C1/C2 reaches ~10,000. All moved content lives in the appendix; nothing is deleted.

## WHY NOT EXECUTED BLIND NOW
A 4,000-word cut is a final production pass with many voice-and-priority judgments (what stays in
the main text is the author's call), the content additions it would cut around are still unreviewed,
and aggressively cutting the robustness transparency that just answered the referees would be
counterproductive at this moment. The safe boilerplate/redundancy trims are applied now as a
down-payment; the structural cut should be the author's final step, guided by this map.
