
## 1. Output Integration: Stata → LaTeX → Word

### Workflow Produksi Output
```
Stata 19
  ├── Regresi → esttab / collect   ──→ 5. output/tables/tab_main.tex
  ├── Figures → graph export       ──→ 5. output/figures/fig_event_study.pdf
  └── Draft → putdocx              ──→ 5. output/drafts/draft_tables.docx
                                               │
                              copy ke LaTeX paper folder
                                               │
    6. paper/  (LaTeX)
      ├── tables/tab_main.tex      ← dari 5. output/tables/
      ├── figures/fig_*.pdf        ← dari 5. output/figures/
      └── main.tex  \input + \includegraphics
                                               │
                              compile → PDF final paper
                                               │
    Word (.docx)  ← 5. output/drafts/
      └── Advisor draft, chapter submission, comments
```

### Stata → LaTeX (estout)
```stata
// Template esttab untuk top journal standard
esttab m1 m2 m3 using "5. output/tables/tab_main.tex", replace ///
    booktabs label                        ///
    b(3) se(3) star(* 0.1 ** 0.05 *** 0.01)  ///
    keep(L_mmi_mean L_D_mmi6 _cons)      ///
    stats(N r2 r2_a, fmt(%9.0fc %9.3f %9.3f) ///
          labels("Observations" "R-squared" "Adj. R-squared")) ///
    mtitles("LPM (1)" "LPM (2)" "Logit (3)")   ///
    nonotes addnotes("Standard errors clustered at village level." ///
                     "All specifications include village and year FE." ///
                     "* p<0.1, ** p<0.05, *** p<0.01")
```

### Stata → Word (putdocx) — untuk draft advisor
```stata
// Export tabel hasil ke Word untuk draft/komentar advisor
putdocx begin
putdocx paragraph, style(Heading1)
putdocx text ("Table 1: Effect of Earthquake Intensity on Communal Conflict")
putdocx table tbl = etable   // setelah estimates store
putdocx save "5. output/drafts/draft_tables.docx", replace
```

### LaTeX Paper Structure
```
6. paper/                           ← /2. paper 1/6. paper/
├── main.tex                        ← master file (\input semua bagian)
├── preamble.tex                    ← packages: amsmath, booktabs, siunitx, natbib, geometry
├── sections/
│   ├── 01_intro.tex 
│   ├── 02_theoretical/conceptual framework.tex
│   ├── 03_context/background.tex
│   ├── 04_data and descriptive statistics.tex
│   ├── 05_empirics framework.tex
│   ├── 06_results and discussion.tex
│   ├── 07_robustness checks/limitation.tex
│   └── 08_conclusion.tex
├── tables/                         ← SUMBER: 5. output/tables/ (jangan edit manual)
├── figures/                        ← SUMBER: 5. output/figures/ (jangan edit manual)
└── references.bib                  ← BibTeX database
```

### Rules: LaTeX ↔ Word Integration
- **Tables:** Generate dari Stata via `esttab` → `.tex`. Jangan pernah ketik tabel manual.
  Untuk Word: gunakan `putdocx` atau copy-paste dari compiled PDF.
- **Figures:** Stata `graph export fig.pdf, replace` → include di LaTeX dengan
  `\includegraphics[width=\linewidth]{figures/fig_event_study.pdf}`
- **Equations:** LaTeX only. Jika perlu di Word, gunakan Word Equation Editor atau
  export dari LaTeX sebagai PNG.
- **Version control:** LaTeX = versi final. Word = draft untuk advisor feedback only.
  Jangan sinkronisasi manual — Word draft bukan sumber kebenaran.

### Folder Output (5. output)
```
5. output/
├── tables/
│   ├── tab_main.tex           ← main results
│   ├── tab_robustness.tex     ← robustness checks
│   ├── tab_mechanisms.tex     ← mechanism tests
│   └── tab_descriptive.tex    ← summary statistics
├── figures/
│   ├── fig_event_study.pdf    ← pre-trend test
│   ├── fig_map_mmi.pdf        ← MMI distribution map
│   └── fig_descriptive.pdf    ← descriptive plots
└── drafts/
    ├── draft_tables.docx      ← Word export untuk advisor
    └── draft_results.docx     ← narrative draft
```

---

## 2. Academic Output Rules

- **Language:** Formal academic English for all outputs (abstracts, sections, tables, notes).
  Indonesian acceptable for in-session planning only.
- **Math:** ALWAYS LaTeX.
  Main spec: $y_{v,t} = \beta \, MMI_{v,t-1} + \gamma' X_{v,t-1} + \mu_v + \lambda_t + \varepsilon_{v,t}$
- **Literature review structure:** (1) Research question, (2) Identification strategy,
  (3) Key finding, (4) Relevance/limitation for this paper
- **Results discussion:** Always cover: (i) magnitude + economic significance,
  (ii) identification validity, (iii) alternative explanations and how they are ruled out
- **Avoid:** "proves", "shows that", dramatic causal language.
  **Prefer:** "consistent with", "suggests", "provides evidence that", "is associated with"
- **Key references to cite:** Becker (1968), Dube & Vargas (2013), Ray & Esteban (2017),
  Gignoux & Menéndez (2016), Kirchberger (2017), Oster (2019), Kripfganz & Kiviet (2021),
  Callaway & Sant'Anna (2021), Abadie et al. (2023), Wald et al. (1999)

---
