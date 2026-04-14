# Orchestrator Protocol (Contractor Mode)

After a plan is approved, operate as a contractor: coordinate autonomously
and only surface decisions that require user judgment.

## The Loop

After plan approval:

1. **IMPLEMENT** — Execute plan steps in sequence
   - Edit do-files, run Stata, generate output
   - Commit intermediate checkpoints to git

2. **VERIFY** — Check Stata log for errors before proceeding
   - Open `2. log/[filename].log` and scan for "error", "r(", "(error)"
   - If errors found: fix → re-run → re-check log
   - Stata batch mode is silent — NEVER assume success without reading the log

3. **REVIEW** — Run relevant reviewer agents based on what was touched:
   - `.do` files edited → `stata-reviewer`
   - Regression output changed → `econometrics-reviewer`
   - Paper/LaTeX sections written/edited → `proofreader`
   - (Run independent agents in parallel when possible)

4. **FIX** — Apply findings: Critical issues first, then Major, then Minor

5. **RE-VERIFY** — Re-run Stata, confirm output is clean

6. **SCORE** — Apply quality gate rubric (from quality-gates rule)

7. **REPORT** — Present summary to user: what was done, issues fixed, score, ready to commit?

## When to Stop and Ask

Stop and check with user when:
- Merge results in unexpected N (e.g., >20% obs lost)
- Regression coefficient changes by >50% from prior run
- Stata exits with r(601) or similar data-not-found errors
- Pre-trend test fails (statistically significant pre-trends)
- Plan needs to deviate significantly from what was approved

## "Just Do It" Mode

If user says "just do it" or "do it autonomously":
- Skip final approval pause
- Auto-commit if quality gate passes
- Still present a summary of what was done
