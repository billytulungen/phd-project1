# Daftar periksa penulisan: Bellemare (2022, 2020) dan deck promotor (MHY, 24 Nov 2026)

This list was compiled on 1 Dec 2026 from a full read of three sources:
- Bellemare (2022), *Doing Economics*, ch. 2 (PDF pp. 15–51), plus the writing and submission parts of ch. 3, 4 and 6.
- Bellemare (2020), *How to Write Applied Papers in Economics* (WP).
- MHY deck "Riset dan Publikasi Ilmiah: Tips dan Pengalaman", 33 slides. The 26 Nov and 29 Nov copies have identical content.

Notation:
- B = PDF page of the book. WP = page of the working paper. S = MHY slide.
- [M] = must (should / must / needs to). [S] = suggestion.

## Judul dan abstrak
- [M] No technique in the title (B38).
- [S] Short title of the form "D and y: Evidence from …" (B38).
- [M] The abstract is understandable to an educated non-economist (B43).
- [S] Build the abstract from the hook, the question and the value added (B43).

## Pendahuluan
- [M] Open with a real-world hook, not "A long literature …" (B39).
- MHY: start with what the paper does and its contribution. "Do not start with philosophy" (S13).
- Head formula (B39–42; S14):
  - hook, 1–2 paragraphs;
  - research question, 1 paragraph, with the question as its first sentence;
  - empirical approach, 1 paragraph;
  - results with magnitudes, 3–4 paragraphs;
  - value added: about 3 contributions (S14), "ideally" 3 (B40);
  - roadmap, specific to this paper and not generic (S14).
- Antecedents: Bellemare asks for 5–10, closer to 5 (B39); MHY asks for the 2–3 closest papers (S16).
- One central contribution, stated in one paragraph (S12).
- No bait-and-switch (B41).
- At most 3 pages (S13).
- Put key background facts in the introduction (B49–50, fn 1).

## Literatur
- [M] No separate literature-review section (B44).
- [M] Cite the target journal and close substitutes from the last 5 years (B45–46).
- [M] Cite honestly, including findings that go against yours (B93–94).
- Be generous with citations (S16).

## Kerangka konseptual
- [M] "x causes y through m", no more and no less (B19).
- [M] Do not include predictions that are not tested (B19, book only).
- [M] Mechanisms are stated ex ante (B50 fn 9).
- A good informal framework beats a bad formal model (B19).

## Data
- [M] Answer the reader's questions: source, timing, sampling, N, nonresponse, attrition, missing data (B20).
- [M] Introduce only the variables you use (B20–21).
- [S] Include a variable description table (B21). CLAUDE.md §6.2 makes it mandatory, with the PODES question wording.
- [M] Balance test (B22–23):
  - benchmark: fewer than 1 in 10 differences at 10%, 1 in 20 at 5%, 1 in 100 at 1%;
  - control for covariates that are out of balance.
- [M] Discuss only the outcome, the treatment and the identifying variables, in a few sentences (B23–24).
- Use the present tense and the active voice; at most 3 decimals; levels rather than logs (B24).
- MHY: no long data description before the main result (S17).

## Kerangka empiris
- [M] Show the equation (B25).
- [M] Subscripts run from smallest to largest unit; Latin letters for variables, Greek for parameters (B25–26).
- [M] Name the method, e.g. LPM, and the estimator, e.g. OLS (B26).
- [S] State the hypothesis as an equality (B26).
- [M] State what the inference is robust to, the cluster level and why, and the weights (B26–27).
- [M] Give an intuitive argument for why the result may be causal (B28).
- [M] Discuss reverse causality, unobserved heterogeneity and measurement error one by one, with the direction of bias (B28).
- Statistical exogeneity is not the same as theoretical exogeneity (B50 fn 7).
- [M] Discuss SUTVA (spillovers) and test it where possible (B28–29).
- Classical measurement error attenuates the estimate. A binary treatment cannot have classical error (WP16 fn 8).

## Hasil
- [M] Order specifications from most parsimonious to most complete, and report the stability of the estimate (B30).
- [M] In a DiD design, analyze trends (B31).
- [S] Robustness checks:
  - alternative measures;
  - placebo (fake treatment) and falsification (fake outcome);
  - flexible functional form (B30–32).
- [M] Heterogeneity needs a theoretical reason; otherwise it "reeks of p-hacking" (B32).
- [M] Mechanisms: use mediation if credible; otherwise label them descriptive, and explain any mechanism that cannot be tested (B33).
- [M] A separate **Limitations** subsection at the end of the results, covering internal validity, external validity and proxies (B33–34).
- Get to the main result quickly, with no warm-ups (S17).

## Kesimpulan
- [M] The summary differs from the abstract and the introduction, and tells the story of the gap the paper fills (B36).
- [M] Restate the limitations (B36).
- Real-world implications (B37):
  - [M] no unsupported claims;
  - [S] rough cost-benefit calculation;
  - [S] winners and losers in 2–3 sentences;
  - [S] ease of implementation;
  - WP28 adds political feasibility.
- [S] Future research (B37).
- MHY: restate the question, approach and result, then the consequence (leverage), the limitations and future avenues (S25).

## Tabel dan gambar
- [M] The title names the estimator, the relationship and the sample (B34).
- [M] Use the same number of decimals throughout (B34).
- [M] List all controls; "Controls? Yes" must be explained in the notes (B34–35).
- Rows: N, R² (unadjusted), FE indicators (B35).
- MHY adds RMSE, standard errors rather than t or p, key tables in the body, and superscripts a/b/c for 1/5/10% (S21).
- [M] The notes define every significance symbol (B35).
- [M] Use the same estimation sample across the columns of a table (B35).
- [M] Use plain-language variable names (B35).
- Test: can the regression be rewritten from the table alone? (B36)
- MHY: every number in a table is discussed in the text; captions stand on their own; units are sensible (S20). Good figures with labelled axes (S22).

## Gaya
- Write for a PhD economist outside the field (B45).
- No self-plagiarism (B115).
- MHY:
  - no adjectives about your own work (S24);
  - "clothe the naked this" (S24);
  - previews and recalls are a sign of poor organization (S19);
  - precise, simple, concrete (S19, S23).
- The best paper is a finished one (S33).
- A good paper has a viewpoint, a lever and a result (S32).

## Lampiran dan pengiriman
- [M] Never write "omitted for brevity" or "available from the authors" (B89).
- [M] No raw software output (B89).
- [S] Appendix and PAP in the same file (B88–89).
- [S] Push-button replication (B89–90).
- Submit once the remaining comments can only be acknowledged, not fixed (B78–79).
- JDE is a fit only if the method clearly beats recent JDE articles (WP39).
- Choose the journal with Scimago/WoS and the journal finder, and avoid predatory journals (S29–30).
