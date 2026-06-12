---
paths:
  - "**/.claude/skills/**"
  - "**/.claude/rules/skills-reference.md"
  - "**/CLAUDE.md"
---

# Skill Governance

Skills are reusable instruction bundles for recurring research workflows. Treat
them as project SOPs: they specify how an agent should think about a repeated
task.

## When to Create a Skill

Create or update a skill only when:

- the task recurs;
- the output structure should be consistent;
- the workflow encodes Paper 1-specific judgment;
- repeatedly re-prompting would risk inconsistency.

Do not create skills for one-off tasks.

## Design Rules

- Start narrow and opinionated.
- The `description` must be a trigger condition, not a vague title.
- Keep `SKILL.md` concise; move large examples to references only when needed.
- State required inputs and exact output structure.
- Include verification rules and failure labels such as `BELUM TERVERIFIKASI`.
- Test skills on real Paper 1 tasks and revise when the output misses context.

## Project-Level vs User-Level

Use project-level skills in `.claude/skills/` for Paper 1 workflows that should
travel with this project.

Use user-level/global skills only for general personal workflows. Too many
global skills consume context and may trigger unexpectedly.

## Third-Party Skill Safety

Treat third-party skills like software dependencies:

- read the skill before installing;
- avoid untrusted skills that request broad file access or shell commands;
- do not install skills that could leak confidential BPS/SUSENAS/PODES/IFLS
  data;
- prefer project-local skills written for this paper over generic marketplace
  skills.

## Current Project Skill Philosophy

Paper 1 skills should support:

- literature extraction;
- demanding adviser/referee critique;
- strategic revision planning;
- identification checks;
- reproducible analysis and tables.

They should not replace the author's judgment about contribution,
identification, mechanism interpretation, or scope.
