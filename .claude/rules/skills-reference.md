---
paths:
  - "**/*.tex"
  - "**/6. paper/**"
  - "**/sections/**"
  - "**/references.bib"
  - "**/CLAUDE.md"
---

# Slash Commands & Skills Reference

All of these are invoked with `/name`. Commands and skills are both installed —
the distinction is technical (where they live), but both work the same way.

---

## Commands (in `~/.claude/commands/`) — Multi-Agent Workflows

These orchestrate multiple agents in parallel and produce formal reports.

| Command | When to Use |
|---------|-------------|
| `/review-paper` | Pre-submission: 6-agent referee report. Specify target journal: "review my paper targeting AEJ:Applied". Use when draft is near-complete. |
| `/review-paper-light` | Quick 2-agent check: contribution + identification + causal overclaiming. ~1 minute. Use for early drafts or after major revisions. |
| `/review-paper-code` | Reproducibility audit: checks that code matches paper's empirical claims. Use before uploading replication package. |
| `/review-grant` | 6-agent panel review for grant proposals. |
| `/review-pap` | 6-agent review for pre-analysis plan (PAP) registration. |

---

## Skills (in `~/.claude/skills/`) — Specialized Workflows

These are single-agent skills triggered by context or user request.

### Paper Review & Editorial

| Skill | When to Use |
|-------|-------------|
| `/paper-review` | Structured summary of any academic paper — extracts question, ID strategy, findings with magnitudes, mechanism, threats. Use when reading literature. |
| `/paper-editor` | 7-audit editorial review (finance-calibrated). Alternative to `the-editor` agent — covers abstract, intro, argumentation, prose, citations. Also handles R&R. |
| `/econ-write` | Full economics writing assistant (Cochrane, Shapiro, McCloskey). Drafting, revising, structuring any section. Also handles LaTeX formatting. |

### Code & Data Quality

| Skill | When to Use |
|-------|-------------|
| `/code-audit` | Two-phase code review for research scripts (Stata, Python, R). Phase 1 static read-only; Phase 2 execution only with approval. |
| `/data-profiler` | Systematic dataset profiling before analysis — unit of observation, panel structure, variable definitions, data quality. Use when starting with a new PODES wave or dataset. |

### Writing Quality

| Skill | When to Use |
|-------|-------------|
| `/deslop` | Remove AI writing patterns, predictable tropes, and formulaic phrases. Use before sending any text to advisor or journal. |

### R Code

| Skill | When to Use |
|-------|-------------|
| `/r-empirical-finance` | R conventions using `fixest` + `ggplot2`. Use when writing Conley SE estimation or staggered DiD plots in R. `feols()` = equivalent of `reghdfe` in Stata. |

### Presentations

| Skill | When to Use |
|-------|-------------|
| `/beamer-check` | Compile → inspect → fix loop for LaTeX Beamer slides. Use before any seminar or conference presentation. |

---

## When to Use What

| Task | Best Tool |
|------|-----------|
| Stata code quality + run verification | `stata-reviewer` agent (runs Stata MCP) |
| Econometric specification audit | `econometrics-reviewer` agent (5-lens) |
| Grammar + causal language check | `proofreader` agent |
| Literature paper reading | `literature-reviewer` agent OR `/paper-review` |
| Pre-submission full review (economics) | `the-editor` agent (econ + Indonesia calibrated) |
| Pre-submission full review (multi-agent) | `/review-paper` command |
| Quick identification check | `/review-paper-light` command |
| Replication package check | `/review-paper-code` command |
| Any writing / drafting | `/econ-write` |
| New dataset exploration | `/data-profiler` |
| Code quality review | `/code-audit` |
| R for Conley SEs / staggered DiD plots | `/r-empirical-finance` |
| Remove AI writing | `/deslop` |
| Slides check | `/beamer-check` |

---

## Not Installed (do not invoke)

| Command | Note |
|---------|------|
| `/run-analysis` | Does not exist — use `stata-reviewer` agent + orchestrator protocol |
| `/make-tables` | Does not exist — use `esttab` in Stata directly |
| `/check-id` | Does not exist — use `econometrics-reviewer` agent |
