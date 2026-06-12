# /review-paper

Run a full Paper 1 referee-style review using the agent system. This command is
for major checks before sending the paper to an advisor, seminar, working-paper
circulation, or journal.

---

## Purpose

Evaluate whether Paper 1 is credible as an applied economics paper on:

`earthquake exposure -> mechanisms -> communal conflict`

The review must be adversarial, evidence-based, and grounded in verified files,
logs, tables, and survey metadata. Do not invent sample sizes, coefficients,
questionnaire text, variable names, or match rates.

---

## Agent Sequence

Use `paper1-orchestrator` to coordinate the workflow.

### Review Block A: Data Provenance and Variable Traceability

Use:

- `podes-layout-auditor`
- `susenas-mechanism-auditor`
- `ifls-social-capital-auditor`
- `mechanism-synthesis-verifier`

Required checks:

- if searchable source text is missing or stale, run MarkItDown ingestion first:
  `python3 "2. paper 1/1. dofiles/00_ingest_source_documents_markitdown.py" --group all`;
- after ingestion or catalog updates, rebuild the queryable audit database:
  `python3 "2. paper 1/1. dofiles/00_build_research_catalog_database.py"`;
- use `3. temp/research_database/paper1_research_catalog.sqlite` as the reusable source/variable audit database;
- use `3. temp/markitdown/` only as a source-text cache, not as authoritative evidence;
- every mechanism variable is traceable to questionnaire/layout/raw metadata;
- PODES field years are correct, especially PODES 2003 = field year 2002;
- generated variables have explicit formulas;
- variables are classified as main, appendix, cross-sectional validation, or literature-only.

### Review Block B: Treatment and Unit Construction

Use:

- `earthquake-exposure-auditor`
- `village-crosswalk-auditor`

Required checks:

- MMI/PGA/PGV construction is documented;
- raster-to-village aggregation follows event mean then annual/window max;
- treatment timing follows actual PODES field timing;
- lags are used in regressions;
- village crosswalk, pemekaran, match rates, and attrition are documented.

### Review Block C: Outcome and Robustness Data

Use:

- `acled-conflict-auditor`
- `podes-layout-auditor`

Required checks:

- PODES perkelahian massal/conflict outcome is correctly harmonized;
- ACLED is used only as robustness unless explicitly justified otherwise;
- ACLED event filters, spatial joins, and timing are documented.

### Review Block D: Identification and Falsification

Use:

- `econometrics-reviewer`
- `falsification-placebo-auditor`
- `mechanism-literature-verifier`

Required checks:

- estimand is clear;
- parallel trends and event studies are reported;
- staggered-DiD concerns are addressed;
- placebo, SUTVA, alternative threshold, PGA/PGV, and clustering checks are assessed;
- negative or positive reduced-form signs are interpreted through tested channels, not assumed.

### Review Block E: Code, Tables, and Replication

Use:

- `stata-reviewer`
- `results-table-auditor`
- `replication-package-auditor`

Required checks:

- do-files run or logs are inspected;
- merges and sample sizes are verified;
- tables report N, baseline means, fixed effects, clustering, sample, and time period;
- every text claim matches output;
- pipeline can be reproduced from documented inputs.

### Review Block F: Writing and Editorial Review

Use:

- `the-editor`
- `proofreader`
- `literature-reviewer`

Required checks:

- abstract and introduction state question, design, result, magnitude, and contribution early;
- literature positioning is contribution-based;
- causal language is appropriate;
- figures and tables are cited and explained;
- paper is honest about data limitations and mechanism interpretation.
- use comments-first editing for important prose: flag unclear logic and weak evidence before rewriting;
- preserve the author's voice and argument ownership; do not replace core reasoning with generic prose.

---

## Required Final Report

Create a report with these sections:

1. Executive verdict: top-journal readiness score from 0 to 10.
2. Critical blockers.
3. Major revisions.
4. Minor revisions.
5. Treatment/exposure audit.
6. Village crosswalk and attrition audit.
7. Outcome audit: PODES and ACLED.
8. Mechanism audit: main, appendix, validation, literature-only.
9. Identification and falsification audit.
10. Code, table, and replication audit.
11. Writing/editorial audit.
12. Strategic revision plan:
    - discrete tasks;
    - priority;
    - dependency or blocker;
    - task type: empirical, data, identification, robustness, mechanism, writing, literature, or editorial;
    - collateral risks.
13. Recommended next 10 actions in priority order.

Use exact file references where possible. If something is not verified, write:

`BELUM TERVERIFIKASI — perlu cek file/log/data sumber.`
