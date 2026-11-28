# Diagnosis of v3 against the Craft of Research checklist

Date: 13 November 2026. Object: `main_v3_asal.tex` (51 pages). Line numbers refer to that file. The diagnosis was written before any rewriting.

## 1. Three-step sentence, problem, paraphrase test

**Three-step sentence.** It can be filled in: "I study communal conflict in villages after damaging earthquake shaking, because I want to find out whether damaging shaking itself changes the probability that a village reports a mass fight, so that readers can judge whether disasters set off conflict through scarcity and contests over aid at the level where conflict happens." v3 blurs step 2. Its question sentence (L47) asks two things at once: the effect, and "how much of the answer a national village census can deliver". The second is a question about the instrument, and it pulls the contribution towards method.

**Problem = condition + consequence.** The condition is stated (L45: "published estimates disagree in sign"). The consequence is missing. v3 never says what the reader loses by not knowing the village-level answer. The cost is there in the material: the contest and cohesion models are about neighbours and groups inside a community, and the evidence compares countries, districts or single disasters, so the theory is untested at its own unit and nobody can say whether reconstruction resources carry a conflict risk. v4 states it.

**Paraphrase test** (introduction + first paragraph of each section + conclusion → two sentences). What a reader gets from v3: "A village census can register earthquakes; with seven earthquakes it bounds only very large increases in mass fights." That is correct but it is a statement about a census. The economic statement (what the bound disciplines in the disaster–conflict literature, and why single-disaster estimates of either sign are fragile) appears only in pieces: L55 last sentence, L59 last sentence, L405.

## 2. Frame

| Check | v3 | Verdict |
|---|---|---|
| Main point at the end of the introduction | Results sit in the middle (L53–57); the introduction ends on the roadmap (L61). The contribution paragraph (L59) ends with the point, but framed as what "a census ... can and cannot establish". | Partly. Move the point to the close of the contribution paragraph in economic terms; keep the roadmap short. |
| Point returns, more specific, at the start of the conclusion | The conclusion opens with context and the phrase "This paper put it to a demanding use" (L399). The estimate arrives in the third paragraph (L403). | Fails. Reverse the order. |
| Each section opens with its point | Background (L67) opens with plate tectonics; Data (L100) with the list of waves; Empirical Framework (L205) with notation; Results (L291) with the first stage, without saying what the section will show. Conceptual Framework (L81) is the only section that opens with its claim. | Mostly fails. |
| Sections = reasons | Results subsections follow the order of the analysis (first stage, main, pre-periods, robustness, mechanisms, heterogeneity). Robustness is ordered by row group of the table, not by objection. | Reorder robustness by threat. |

## 3. Evidence: tables and figures

| Exhibit | How v3 introduces it | Verdict |
|---|---|---|
| Table 1 (wording), Table 2 (schedule) | "Table X gives ..." | Descriptive tables; acceptable, but the sentence should say what to look for (the 2014 wording change; which earthquakes the disaster item covers). |
| Table 3 (episodes, balance) | Numbers in text first, table after | Good; add a claim sentence. |
| Table 4 (main) | "Table 4 reports the primary estimate in row (1), the secondary estimands in rows (2) to (4) ..." (L295) | A table of contents, not a claim. |
| Figure 2 (leave-one-out) | "shows where the average comes from" | Close to a claim; make it one. |
| Table 5 and Figure 3 (leads) | "report the leads" (L317) | No claim. |
| Figure 4 (levels) | "The averages conceal large movements in single episodes" | Good. |
| Table 6 (mechanisms), Table 7 (heterogeneity) | "reports the three pre-specified mechanism tests" | No claim. |
| Appendix Table A1 | "changes one element of the design per row" | No claim. |

Interpretation relative to the baseline is present for the main estimate and missing or late for most secondary rows. The economic meaning of the bound (about 62 unit reports; a rise from 3.1 to 7.5 percent) appears only in the conclusion (L403).

## 4. Warrants

| Warrant | Where v3 states it | Verdict |
|---|---|---|
| Parallel trends and its testable parts | L249, before results. Testable and untestable parts are not separated. | Keep; separate the parts. |
| How to read a null | Only as a procedural rule in §5.7 (L285), after the whole design. Not stated as a principle. | State before the main estimate: only effects outside the interval are excluded; sizes are judged against the baseline; the MDE says what the design could detect. |
| First stage as validation of the exposure measure | Only as rule "if the first stage were not positive, the claim would be downgraded" (L285). | State the if–then before the first-stage result. |
| Shock-level inference | L267, one sentence with a citation. | Adequate; shorten what follows. |

## 5. Objections

| Objection | v3 | Gap |
|---|---|---|
| COVID-era episodes | L257, L351, limitation 6 | Answered, but split across three places. |
| Palu / West Sumatra pre-period movement | L331, openly | Good. Not carried into the introduction in concrete terms. |
| Few earthquakes | L383, limitation 3 | Good. |
| Recall window | L75, L145, limitation 5 | Direction of the consequence not stated (responses that end before the window opens are unseen, which biases toward zero for short-lived effects). |
| Reporting changes | L255: item non-response and deaths | Direction of bias not stated. |
| Spillovers | L259, L365 | Direction not stated (spillover into comparison units biases the contrast downward). |
| ShakeMap selection | One clause at L255 ("felt reports that scale with population") and the alternative-grid row | Direction not stated; version choice not discussed as a threat. |

There is no single place where each threat is taken in turn with the direction of its bias and what the data can show. Identification (L249–259) mixes assumptions, threats and the list of checks.

## 6. Process narration in the body (flawed plan 1)

- L100: "I re-ran their published code on my own PODES files ..., changing only what the file formats required".
- L104: "An earlier version of this paper used a village lineage that I built ...".
- L235: "An earlier version of the plan described τ^A as a bracket ...".
- L263: "in the earlier analysis of these data, which used whole-footprint felt units, the West Sumatra first stage was −3.1".
- L273: a full paragraph on the history of the placebo-in-time inference.
- L299: "narrower because the procedure undercovers" (history of a rejected procedure in the main result paragraph).
- L355: "the lineage ... that the earlier version of this paper used".
- L393: limitation 8 repeats the disclosure.

The disclosure paragraph (L51) stays, as required. The rest moves to Appendix B or is rewritten as a statement about the design.

## 7. Completeness gaps that existing material can fill

- Institutional background on relief and reconstruction is one paragraph.
- The framework lists predictions in prose; `B_kerangka_konseptual.md` has a map from prediction to census item to predicted sign that is not in the paper.
- No paragraph says what the mass-fight item measures as a proxy, what it misses and how its error affects the estimate.
- Power is scattered over L275, L299 and L379.
- Limitations are nine numbered items, not grouped as internal validity, external validity and proxies (Bellemare).

## 8. Style

- Subjects are often procedures or abstractions ("The estimand is ...", "The checks are ...", "The comparison group matters most"), not the actors of the story (villages, village heads, units, earthquakes).
- Number chains: L301, L317, L343 and L355 each carry six to twelve numbers in one paragraph with the interpretation at the end or absent.
- New terms arrive mid-sentence (L49 defines unit, treated, comparison, MMI and episode in one paragraph).
- "Communal violence", "collective violence", "mass fight", "conflict" and "fight" alternate. v4 uses "communal conflict" for the concept and "mass fight" for the census measure.
- No AI filler found; one "therefore" chain in L67.

## 9. Plan for v4

1. Introduction: hook → common ground and its gap (condition + cost) → question → approach → results with magnitudes (first stage, bound, what the bound means, episodes and pre-periods, mechanisms) → contribution as intellectual history, ending on the main point → disclosure → roadmap.
2. Background gains a subsection on relief and reconstruction; the framework gains the prediction map.
3. Data gains "what the item measures and misses".
4. Empirical framework: estimand → estimation → identification (the warrant, testable and untestable parts) → threats one by one with direction of bias (with a summary table without numbers) → comparison group → inference → power and reading a null → pre-trends and sensitivity → rules.
5. Results: first stage (warrant first) → main estimate → what the bound means → episodes → pre-periods → threats revisited, ordered by objection → mechanisms → heterogeneity → limitations grouped as internal validity, external validity, proxies.
6. Conclusion in reverse order: specific point → significance → further research → policy last.
7. Process narration to Appendix B (new subsection on the placebo-in-time procedure); Appendix B otherwise intact.
