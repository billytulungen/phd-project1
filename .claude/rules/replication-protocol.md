---
paths:
  - "**/Replication*/**"
  - "**/replication*/**"
  - "**/compare_*.do"
  - "**/check_*.do"
---

# Replication Protocol

## Gold Standard Principle

When replicating a paper or translating code across tools (e.g., Stata → R),
match the original EXACTLY before extending.

## Phase 1: Inventory Original

Before writing any code:
1. Record all "gold standard" target numbers from the paper:
   - Table X, Column Y: coefficient = Z.ZZZ, SE = W.WWW
   - N = NNNN, R² = 0.XXX
2. Save target table to: `quality_reports/replication_targets.md`
3. Note the exact specification: controls, FE, clustering, sample restrictions

## Phase 2: Match Original

When implementing:
- Mirror the original specification EXACTLY
  - Same covariates (even if you disagree)
  - Same clustering level
  - Same sample restrictions
  - Same lag structure
- Use the same estimator (don't substitute `reghdfe` for `xtreg` without confirmation)

## Phase 3: Verify Match

After running:
1. Compare every target number:
   ```
   Paper: β = 0.123, SE = 0.045
   Ours:  β = 0.124, SE = 0.045  ← OK (rounding)
   ```
2. Acceptable tolerance:
   - Coefficients: |paper - ours| < 0.01
   - Standard errors: |paper - ours| < 0.05
   - N: must match exactly (or document why not)

3. **If mismatch outside tolerance: STOP.**
   - Do not proceed to extension
   - Investigate: wrong sample, wrong lag, wrong FE, wrong clustering?
   - Document the discrepancy in `quality_reports/replication_[paper]_notes.md`

## Phase 4: Extend (Only After Phase 3 Passes)

Once gold standard is matched:
- Implement course-specific or dissertation-specific extensions
- New estimators, new specifications, new figures
- Clearly mark extensions as "Extension" in comments: `// EXTENSION: ...`

## Tolerance Table

| Metric | Acceptable Difference |
|--------|----------------------|
| Coefficient | < 0.01 |
| Standard error | < 0.05 |
| N | 0 (exact match required) |
| R² | < 0.005 |
| p-value | < 0.01 |
