---
paths:
  - "**/*.tex"
  - "**/6. paper/**"
  - "**/sections/**"
  - "**/references.bib"
  - "**/CLAUDE.md"
---

# Slash Commands, Skills, and Agents Reference

This file lists the workflows that are actually installed in this project. Do not
invoke commands or skills that are not listed here as installed.

---

## Installed Commands (in `.claude/commands/`)

These orchestrate multiple agents in parallel and produce formal reports.

| Command | When to Use |
|---------|-------------|
| `/review-paper` | Full Paper 1 referee-style review using the orchestrator and specialist agents: data provenance, exposure, crosswalk, ACLED, identification, falsification, Stata, tables, replication, and writing. |

---

## Installed Skills (in `.claude/skills/`)

These are single-agent skills triggered by context or user request.

### Code & Data Quality

| Skill | When to Use |
|-------|-------------|
| `/run-analysis` | Run numbered Stata do-files for a paper, check logs, and report verified results. |
| `/make-tables` | Run the Stata to LaTeX/Word table pipeline, check logs, and verify outputs. |
| `/check-id` | Check identification validity for Paper 1/Paper folders: pre-trends, Oster, staggered DiD, and robustness inventory. |
| `/commit` | Stage, commit, and optionally push appropriate source files after showing status/diff summary. |

### Research Thinking & Writing

| Skill | When to Use |
|-------|-------------|
| `/paper-summary` | Summarize economics papers, seminar papers, or literature PDFs with data, design, results, mechanisms, limitations, and relevance for Paper 1. |
| `/demanding-adviser` | Stress-test a research idea, TOC, mechanism choice, identification design, or Paper 1 framing as a tough adviser/discussant. |
| `/strategic-revision` | Turn promotor, seminar, referee, or editor feedback into a prioritized dependency-aware revision plan. |

## Installed Agents (in `.claude/agents/` and `2. paper 1/.claude/agents/`)

| Agent | When to Use |
|-------|-------------|
| `paper1-orchestrator` | Coordinate large Paper 1 tasks using fan-out, adversarial verification, and synthesis. |
| `podes-layout-auditor` | Audit PODES questionnaires/layouts and variable traceability by wave. |
| `susenas-mechanism-auditor` | Audit Susenas Kor/KP mechanisms and village-year aggregation rules. |
| `ifls-social-capital-auditor` | Audit IFLS coordinate-linked social-capital validation when local files are available. |
| `earthquake-exposure-auditor` | Audit MMI/PGA/PGV exposure construction, timing, thresholds, and measurement error. |
| `village-crosswalk-auditor` | Audit pemekaran, parent crosswalks, match rates, and attrition. |
| `acled-conflict-auditor` | Audit ACLED event filters, spatial join, and comparability with PODES conflict. |
| `falsification-placebo-auditor` | Audit pre-trends, placebo tests, SUTVA, alternative windows, and sensitivity checks. |
| `results-table-auditor` | Audit tables, figures, captions, baseline means, and text-output consistency. |
| `replication-package-auditor` | Audit one-command reproducibility, logs, data lineage, and restricted-data documentation. |
| `econometrics-reviewer` | Review identification, estimands, robustness, and mechanism logic. |
| `mechanism-literature-verifier` | Verify mechanism claims against the disaster/conflict/social-capital literature. |
| `mechanism-synthesis-verifier` | Challenge mechanism classification, source traceability, and overclaims. |
| `stata-reviewer` | Review and verify Stata do-files using Stata MCP where available. |
| `proofreader` | Check academic prose, notation, causal language, and citations. |
| `literature-reviewer` | Read and critically summarize literature in `0. literature/`. |
| `the-editor` | Senior adversarial editorial review for economics papers. |

---

## Key Project Rules

| Rule | Purpose |
|------|---------|
| `permissions-sandboxing-data-governance.md` | Separates folder access, tool access, sandboxing, and restricted-data governance; forbids YOLO-style work on confidential raw data. |
| `structured-data-engineering.md` | Defines database/metadata/QA patterns for source-heavy and large-data workflows. |
| `document-ingestion-markitdown.md` | Governs MarkItDown use for non-confidential source-document extraction. |
| `skill-governance.md` | Defines when project skills should be created or installed. |
| `writing-ai-assistance.md` | Defines comments-first editing, author voice, and strategic revision planning. |

---

## When to Use What

| Task | Best Tool |
|------|-----------|
| Stata code quality + run verification | `stata-reviewer` agent (runs Stata MCP) |
| Econometric specification audit | `econometrics-reviewer` agent (5-lens) |
| Grammar + causal language check | `proofreader` agent |
| Literature paper reading | `literature-reviewer` agent |
| Fast literature summary | `/paper-summary` skill |
| Tough idea/adviser critique | `/demanding-adviser` skill |
| Promotor/referee revision planning | `/strategic-revision` skill |
| Pre-submission full review (economics) | `the-editor` agent (econ + Indonesia calibrated) |
| Pre-submission full review (multi-agent) | `/review-paper` command |
| Quick identification check | `/check-id` skill |
| Replication package check | `replication-package-auditor` agent |
| Run full analysis pipeline | `/run-analysis` skill |
| Generate tables | `/make-tables` skill |
| Commit source changes | `/commit` skill |

---

## Not Installed (do not invoke)

| Command | Note |
|---------|------|
| `/review-paper-light` | Not currently installed. Use `/review-paper` or `econometrics-reviewer` + `the-editor` manually. |
| `/review-paper-code` | Not currently installed. Use `replication-package-auditor` + `results-table-auditor`. |
| `/review-grant` | Not currently installed. |
| `/review-pap` | Not currently installed. |
| `/paper-review` | Not currently installed. Use `literature-reviewer`. |
| `/paper-editor` | Not currently installed. Use `the-editor`. |
| `/econ-write` | Not installed in `.claude/skills`; may exist in Codex skills, but not in Claude project skills. |
| `/code-audit` | Not currently installed. Use `stata-reviewer` for Stata or project rules for Python/R. |
| `/data-profiler` | Not currently installed. Use relevant dataset auditor agents. |
| `/deslop` | Not currently installed. Use `proofreader`. |
| `/r-empirical-finance` | Not currently installed. |
| `/beamer-check` | Not currently installed. |
