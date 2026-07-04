# Paper 1 — Q1 Referee Report (the-editor agent)
Date: 2026-07-05
Reviewer: `the-editor` agent (adversarial, read-only), full main.tex + all cited tables.

## VERDICT
- **Q1 (JDE/EJ/JEEA/WBER): NOT YET** — identification battery is Q1-caliber, but a cluster of
  internal numerical contradictions (stale tables never regenerated after the timing fix)
  would get the paper bounced by any referee who cross-checks tables vs text.
  **Fixable in ~1–2 weeks of table regeneration — mechanical, not design.**
- **Top-5: large distance** — no formal model, no "wow", magnitude moderate; strong
  field-journal paper (JDE/AEJ:Applied/EJ) after cleanup.

## CRITICAL (block submission)
- **C1** `tab_estimator_comparison.tex` stale: CS nb2005 cell −0.0243 vs headline −0.0288;
  nb2008/nb2011 cells wrong-signed w/ blown SEs (old broken time(year_podes) spec);
  ever-treated listed 1,446 vs 2,928 in fresh tables. → REGENERATE whole table (or drop
  nb2008/nb2011 CS cells with explanation).
- **C2** Appendix `tab:group_att` silently missing **G6** while text claims cohorts G4–G8.
  (Fresh windowed csdid estat group also showed no G6 — must be explained, not silent.)
- **C3** Data section arithmetic: "64,771 villages × 8 = 489,824" is wrong; correct count
  61,228 (quickref, MCP-verified). Fix line ~272.

## MAJOR
- **M1** Sun–Abraham (2021): NO bib entry, never \citep'd — headline estimator! Add
  Journal of Econometrics 225(2) entry.
- **M2** Dose-response "monotone" true only for TWFE; CS(2021) VII = −0.0105 ns (in table,
  never discussed in text). Discuss the divergence explicitly (small-N explanation).
- **M3** Three different "absorbing TWFE" values (−0.0203 / −0.030 / −0.0266) used
  interchangeably — add one reconciliation note (different samples/controls).
- **M4** `tab_robust_extra_summary.tex` footnote cites −0.030 TWFE "in Table
  staggered_nb2005" — that table has no TWFE row. Fix pointer.
- **M5** PGA paragraph asserts "negative but imprecise" with NO number/table — and PGA is
  actually data-blocked. Remove claim; state honestly in limitations.
- **M6** Orphan bib entries: kripfganz_kiviet2021 (KLS mandated by own protocol, never run),
  roth_et_al2023 unused. Execute or remove.

## MINOR
- Event-study range text inconsistency (−0.023..−0.041 vs correct −0.017..−0.041).
- "theft robust to controls +0.062***" asserted in prose with no table column.
- extra_summary labels single-lag TWFE (−0.005*) as "Primary specification" — mislabel.

## Mechanism vulnerability (Referee-2 #1, unaddressed)
**Same-reporter bias:** all four outcomes (conflict, theft, robbery, assault) self-reported
by the same kepala desa on the same form. Post-quake administrative disruption could
differentially suppress reporting of diffuse/socially-costly "communal conflict" while
countable "theft" unaffected → reporting-salience story, not behavioral. Needs a paragraph
+ ideally a falsification (routine PODES reporting item as placebo outcome).

## Referee-2 objections
1. Same-reporter/reporting-capacity story (no current defense) → falsification test.
2. Estimator-comparison table contradicts headline (no defense) → regenerate (C1).
3. Selection into cohorts à la b2003 failure → already well-defended (pre-trends,
   HonestDiD); foreground the b2003-fail/nb2005-pass comparison more.

## Root cause (reviewer's diagnosis)
All contradictions trace to tables generated under the old spec that were never
regenerated after the windowed-timing fix; some were prose-patched (b2003) but not others.
Fix the table pipeline consistency → paper becomes strong JDE/AEJ:Applied/EJ submission.
