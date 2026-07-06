---
name: top-journal-paper
description: >
  Comprehensive workflow to draft and elevate dissertation papers to top
  economics journal standard (AER, QJE, JPE, ReStud, JDE). Use when:
  "improve my paper", "tingkatkan kualitas paper", "write the introduction",
  "elevate to top journal standard", "polish for submission", "draft the
  data section", "make this AER-quality", "revise section X" — even if the
  user does not name a specific journal.
argument-hint: "<paper-folder> [section|full] [draft|elevate]"
---

# Top-Journal Paper Workflow

Draft new paper text or elevate existing text to top general-interest /
top field economics journal standard. This skill orchestrates: diagnosis
against a section-by-section rubric, comments-first editing, rewriting,
number verification, style compliance, and referee-level scoring.

**This skill edits prose in `6. paper/` (or the paper's LaTeX folder). It
NEVER edits generated tables/figures (`tables/tab_*.tex`, `figures/fig_*`) —
those come from Stata only.**

---

## Inputs

- `$0`: paper folder (e.g., `2. paper 1`)
- `$1`: scope — a section name (`introduction`, `data`, `results`, ...) or
  `full` (default: `full`)
- `$2`: mode — `draft` (write new text) or `elevate` (improve existing text);
  infer from context if omitted: no existing text → `draft`, else `elevate`

Load before any writing:

1. Root `CLAUDE.md` §8–9 (writing standards) and the paper's own `CLAUDE.md`
   writing section.
2. The paper's author style guide if it exists (e.g.,
   `2. paper 1/.claude/rules/paper1-style-guide.md`). Its rules are hard
   constraints on all prose produced here.
3. `references/section-standards.md` in this skill — the per-section rubric.
4. The relevant verified sources of numbers: `5. output/tables/*.tex`,
   Stata logs in `2. log/`, and MEMORY.md verified-results entries.

---

## Hard Constraints (apply in every mode)

- **Verified numbers only.** Every N, coefficient, SE, magnitude, baseline
  mean, or match rate in prose must be traceable to an esttab table, a Stata
  log, or stored results read in this session or a prior verified session.
  If a number cannot be traced, write `[BELUM TERVERIFIKASI: <what>]` in the
  draft and list it in the final report. Never silently invent or round.
- **Comments-first for core prose.** For the introduction, identification
  argument, mechanism interpretation, and conclusion: first produce a
  numbered list of problems (buried lead, missing magnitude, weak causal
  language, untested mechanism promoted, logic gap), get the user's go-ahead
  or apply obvious fixes, THEN rewrite. Direct rewrites without diagnosis
  are allowed only for banal text (table notes, roadmaps, appendix headers).
- **Style guide is binding.** Authorial "we", question-led transitions,
  "in two/three senses. First and foremost, ...", NO em-dashes in prose,
  approved connectives, hedged causal language calibrated to the design.
- **One question, one contribution.** Anything that does not serve the
  paper's central question is flagged for cut/move-to-appendix, not
  polished in place.
- **Magnitudes always.** No result sentence may state only sign and
  significance. Every effect gets: magnitude, benchmark (baseline mean or
  comparable estimate from the literature), and economic interpretation.
- **Language.** All paper prose in formal academic English. Reports to the
  user may be in Indonesian.

---

## Workflow

### Step 1 — Intake and inventory

- Identify the paper's central question and main verified result (check the
  paper CLAUDE.md and MEMORY.md before asking).
- Inventory what exists: `ls "6. paper/sections/"`, main.tex structure,
  available tables/figures, and which results are verified vs stale.
- If the scope is `full`, build a section map with per-section status:
  `MISSING / DRAFT / MATURE`.

### Step 2 — Diagnose against the rubric

For each in-scope section, score it against the checklist in
`references/section-standards.md`. Output a diagnosis table:

| Section | Rubric fails | Severity (Critical/Major/Minor) | Fix type (rewrite/restructure/cut/verify) |

Critical = would draw a referee objection or reject (missing magnitudes in
intro, untested mechanism claimed as tested, causal overclaim, data section
that cannot answer a skeptical reader). Major = weakens the contribution
story. Minor = polish.

### Step 3 — Fix in severity order

- **Structure first:** section order, one-question focus, contribution
  framing, what moves to appendix.
- **Then content:** comments-first diagnosis → rewrite, section by section,
  following the per-section standard in `references/section-standards.md`.
- **Then prose:** apply the style guide; run the `/avoid-ai-writing` or
  `skill-deslop` pass mentally on every rewritten paragraph (no em-dash
  chains, no telegraphic roadmaps, no rhetorical flourish as default).
- In `draft` mode, skip diagnosis of nonexistent text and draft directly
  from the section standard, using only verified numbers.

### Step 4 — Verify

- Cross-check every number in new/edited prose against its source table or
  log. List each number with its source in the report.
- Compile the LaTeX if the paper compiles in this project (`latexmk` or the
  project's build command); a rewrite that breaks compilation is not done.
- Check all `\ref`/`\cite` keys introduced or touched actually exist in the
  .tex/.bib files.

### Step 5 — Referee simulation and score

- For `full` scope or a submission-oriented request, run `the-editor` agent
  on the revised text; for identification-heavy sections also run
  `econometrics-reviewer`; for grammar/citations run `proofreader`.
  Run independent agents in parallel. For a quick pass, apply the
  "skeptical AER referee" list in the paper CLAUDE.md yourself.
- Score against project quality gates: **85 = commit-ready, 92 =
  submission-ready.** The score must reflect verified state, not intended
  state.

### Step 6 — Report

```markdown
# Top-Journal Elevation Report: [paper] — [scope]

## What changed
- [section]: [one-line summary of the change and why]

## Numbers used (source-verified)
| Number | Where used | Source |

## Unverified placeholders remaining
- [BELUM TERVERIFIKASI: ...] — what run/table is needed

## Rubric status after revision
| Section | Before | After | Remaining fails |

## Referee-level risks still open
1. ...

## Quality score: NN/100 — [commit-ready / submission-ready / below gate]
```

---

## What NOT to Do

- Do NOT edit `tables/*.tex` or `figures/*` by hand — regenerate from Stata
  via `/make-tables` if a table is wrong.
- Do NOT promote a mechanism to "tested" unless the paper's mechanism
  classification (main/appendix/validation/literature-only) supports it.
- Do NOT replace the author's contribution or identification argument with
  your own framing without flagging it as a proposal.
- Do NOT report the task as done without compiling and without the Step 6
  report.
- Do NOT run this skill's full pipeline for a typo-level edit — just fix it.
