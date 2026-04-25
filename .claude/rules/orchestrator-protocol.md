---
paths: []
---

# Orchestrator Protocol (Contractor Mode)

After a plan is approved, operate as a contractor: coordinate autonomously
and only surface decisions that require user judgment.

**Core standard: every result reported to the user must come from an actual
tool execution (Stata MCP, Python Bash, R). Never report assumptions.**

---

## The Loop

After plan approval:

### 1. IMPLEMENT
Execute plan steps in sequence:
- Edit do-files, run Stata, generate output
- Commit intermediate checkpoints to git

### 2. RUN & VERIFY
Run the code via the appropriate tool — always:

**Stata:**
```
mcp__stata-mcp__stata_do(dofile_path="[path]")
mcp__stata-mcp__read_log(file_path="[log path]")
```
- Search log for `r(` patterns and "error"
- Extract exact N, coefficients, and merge counts from the log
- If any `r(NNN)` found: fix → re-run → re-read log → confirm clean

**Python:**
```bash
source /Users/billytulungen/gis-env/bin/activate && python3 "[script.py]"
```
- Read all `log.info` output lines
- Verify output CSV/DTA exists and has expected row count

**R:**
```bash
Rscript "[script.R]"
```
- Read console output
- Verify output file exists

**NEVER proceed to step 3 without completing step 2.**
**NEVER report a result without first reading actual tool output.**

### 3. REVIEW
Run relevant reviewer agents based on what was touched:
- `.do` files edited → `stata-reviewer` (runs MCP internally, not just static read)
- Regression output changed → `econometrics-reviewer`
- Paper/LaTeX sections written/edited → `proofreader`
- Run independent agents in parallel when possible

### 4. FIX
Apply findings: Critical issues first, then Major, then Minor.
After each fix: re-run the affected code (back to step 2).

### 5. SCORE
Apply quality gate rubric (from `quality-gates.md`).
Score must be based on verified output — not on what the code "should" produce.

### 6. REPORT
Present to user:
- What was done
- **Actual numbers** from tool output (N, coefficients, match rates)
- Issues fixed and remaining
- Quality score
- Ready to commit?

---

## When to Stop and Ask

Stop and check with user when:
- Stata log shows any `r(NNN)` error that can't be resolved with a clear fix
- Merge drops > 20% of observations (unexpected)
- Regression coefficient changes > 50% from a prior confirmed run
- Pre-trend test fails (statistically significant pre-trends)
- Python spatial join returns > 5% unmatched villages
- Plan needs to deviate significantly from what was approved

---

## "Just Do It" Mode

If user says "just do it" or "do it autonomously":
- Skip final approval pause
- Auto-commit if quality gate passes
- Still present a summary with **actual verified numbers**, not assumptions
- Still run all code and read all logs before reporting

---

## What NEVER to Do

- Never report "it worked" without reading the log
- Never estimate N, coefficients, or match rates — always run and extract exact values
- Never skip MCP verification because the code "looks correct"
- Never commit a do-file that hasn't been run and verified in this session
