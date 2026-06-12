---
name: paper-summary
description: Use when the user provides an economics paper PDF/path or asks to summarize a paper, prepare for a seminar, extract literature notes, compare a paper to Paper 1, or identify design, data, results, mechanisms, and limitations.
argument-hint: "<pdf-or-paper-path-or-literature-task>"
---

# Paper Summary

Summarize economics papers for research use, not as generic abstracts. The goal
is to help the author decide whether and how a paper matters for Paper 1.

## Inputs

- PDF path, citation, paper title, or folder of papers.
- If the file is local, read the paper directly.
- If only citation/title is given, locate it from `2. paper 1/0. literature/`
  before using web search.

## Output

Use this structure:

1. **One-Sentence Summary**
   - One sentence stating question, design/model, and central finding.

2. **Research Question**
   - What economic question does the paper answer?

3. **Data and Setting**
   - Dataset, geography, period, unit of observation, and sample.

4. **Empirical Strategy or Model**
   - Identification/design/model in plain English.
   - State identifying assumption or core theoretical mechanism.

5. **Key Results**
   - Main magnitudes when available.
   - Separate causal results from descriptive facts.

6. **Mechanism**
   - What mechanism is tested or argued?
   - Is it directly measured, inferred, or only theorized?

7. **Limitations and Threats**
   - Internal validity, measurement, external validity, or interpretation risks.

8. **Relevance for Paper 1**
   - Does it support earthquake exposure, conflict outcome, social capital,
     opportunity cost, state capacity, aid, welfare, or labor-market channels?
   - State whether it is a core citation, supporting citation, contrast case,
     or not relevant.

9. **Follow-Up Actions**
   - Variables to look for, robustness checks to emulate, citations to add, or
     claims to avoid.

## Rules

- Do not overstate a paper's result.
- Do not infer data or sample details if not verified in the paper.
- Translate technical details so a PhD economist outside the subfield can
  understand the argument.
- For Paper 1, explicitly map relevance to:
  `earthquake exposure -> mechanism -> communal conflict`.
