---
paths:
  - "**/*.tex"
  - "**/6. paper/**"
  - "**/sections/**"
  - "**/references.bib"
  - "**/CLAUDE.md"
---

# Pre-Built Skills Reference

These skills are installed and available. Invoke them by name when the situation matches.
They are more powerful than the project-level agents for these specific tasks.

## Paper Review & Editorial

| Skill | When to Use |
|-------|-------------|
| `/review-paper` | Pre-submission: 6-agent referee report targeting a specific journal (e.g., AEJ:Applied, JDE, REStat). Use when draft is near-complete. |
| `/review-paper-light` | Quick 2-agent check: contribution + identification. Use for early drafts or after major revisions. ~1 minute. |
| `/review-paper-code` | Reproducibility audit: checks that code matches paper claims. Use before uploading replication package. |
| `/paper-editor` | 7-audit editorial protocol (structure, argument, prose, citations, "so what"). Use as final pass before submission. |

## Writing Quality

| Skill | When to Use |
|-------|-------------|
| `/econ-write` | Economics writing assistant drawing on Cochrane, McCloskey, Shapiro, Head, Bellemare, etc. Use when drafting or revising sections. Enforces: topic sentences make claims, numbers over adjectives, no throat-clearing. |
| `/avoid-ai-writing` | Remove AI-isms from prose. Use if text sounds generic or has AI tells. |

## Grant & PAP

| Skill | When to Use |
|-------|-------------|
| `/review-grant` | 6-agent panel review for grant proposals. |
| `/review-pap` | Pre-registration plan review for PAP registration. |

## When to Use Pre-Built Skills vs. Project Agents

| Task | Use |
|------|-----|
| Paper-level pre-submission review | `/review-paper` (pre-built, 6 agents) |
| Quick identification check mid-draft | `/review-paper-light` or `/check-id` |
| Stata code quality check | `stata-reviewer` agent (project) |
| Econometric specification audit | `econometrics-reviewer` agent (project) |
| Grammar + causal language check | `/econ-write` or `proofreader` agent |
| Replication package compliance | `/review-paper-code` |
| Final editorial pass | `/paper-editor` |

## Invocation Notes

- Pre-built skills auto-detect the paper from context
- For `/review-paper`, specify the target journal: "Review my paper targeting AEJ:Applied"
- For `/paper-editor`, works best on the full `main.tex` — point Claude to `6. paper/main.tex`
- These skills can be run standalone or as part of the orchestrator's review step
