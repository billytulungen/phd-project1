---
paths:
  - "**/*.tex"
  - "**/6. paper/**"
  - "**/sections/**"
  - "**/references.bib"
  - "**/CLAUDE.md"
---

# Pre-Built Skills Reference

These skills are confirmed installed at `~/.claude/skills/`.
Invoke by name — Claude auto-detects from context or user request.

---

## Paper Review & Editorial

| Skill | Invoke | When to Use |
|-------|--------|-------------|
| `/paper-review` | "review this paper" / "summarise this for me" | Structured summary of any academic paper — extracts question, ID strategy, findings with magnitudes, mechanism, threats |
| `/paper-editor` | "run The Editor" / "audit this draft" | 7-audit editorial review of working paper — abstract, intro, argumentation, prose, citations, holistic. Also handles R&R / referee responses |
| `/econ-write` | "help me write..." / "rewrite this section" | Full economics writing assistant — drafting, revising, structuring any section (intro, results, conclusion, abstract). Draws on Cochrane, Shapiro, McCloskey, etc. |

**Note:** `/paper-editor` (skill) is finance-oriented. For economics/Indonesia-specific
editorial review with Referee 2 simulation and journal-fit diagnostics, use the
`the-editor` agent (project-level, Paper 1 scope) — it is better calibrated to this paper.

---

## Code & Data Quality

| Skill | Invoke | When to Use |
|-------|--------|-------------|
| `/code-audit` | "audit my code" / "check this script" | Two-phase read-then-run audit for research scripts (Stata, Python, R). Phase 1 static, Phase 2 only with approval. Good for GIS pipeline review |
| `/data-profiler` | "profile this dataset" / "what's in this data" | Systematic profiling before analysis — unit of observation, panel structure, variable definitions, data quality, descriptive stats. Use when starting with a new PODES wave or dataset |

---

## Writing Quality

| Skill | Invoke | When to Use |
|-------|--------|-------------|
| `/deslop` | "deslop this" / "remove AI patterns" | Remove AI writing patterns, predictable tropes, and formulaic phrases from prose. Use before sending any text to advisor or journal |
| `/econ-write` | (see above) | Also handles prose quality, LaTeX formatting, paragraph structure |

---

## R Code

| Skill | Invoke | When to Use |
|-------|--------|-------------|
| `/r-empirical-finance` | "write R code for..." / "help with R" | R conventions for panel data, DiD, event studies using `fixest` and `ggplot2`. Use when writing Conley SE estimation or staggered DiD plots in R. Uses `feols` (fixest) — equivalent to `reghdfe` in Stata |

---

## Presentations

| Skill | Invoke | When to Use |
|-------|--------|-------------|
| `/beamer-check` | "check my slides" / "fix my beamer" | Compile → inspect → fix loop for LaTeX Beamer slide decks. Use before any presentation |

---

## When to Use Skills vs. Project Agents

| Task | Use |
|------|-----|
| Stata code quality check | `stata-reviewer` agent (runs actual Stata via MCP) |
| Econometric spec audit | `econometrics-reviewer` agent (5-lens framework) |
| Grammar + causal language | `proofreader` agent |
| Literature paper summary | `literature-reviewer` agent (Paper 1 scope) OR `/paper-review` skill |
| Pre-submission editorial pass | `the-editor` agent (econ-calibrated) OR `/paper-editor` skill (finance-calibrated) |
| Full paper writing assistance | `/econ-write` |
| Dataset exploration before analysis | `/data-profiler` |
| Code review (Stata/Python/R script) | `/code-audit` |
| Clean AI prose patterns | `/deslop` |
| R code for Conley SEs / staggered plots | `/r-empirical-finance` |

---

## Skills That Do NOT Exist (do not invoke)

These were previously listed but are NOT installed — do not use:

| Fake skill | What to use instead |
|------------|---------------------|
| `/review-paper` | Use `/paper-review` |
| `/review-paper-light` | Use `econometrics-reviewer` agent |
| `/review-paper-code` | Use `/code-audit` |
| `/avoid-ai-writing` | Use `/deslop` |
| `/review-grant` | Not installed |
| `/review-pap` | Not installed |
