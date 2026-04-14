---
paths:
  - "**/*.do"
  - "**/*.tex"
  - "**/5. output/**"
---

# Verification Protocol

## Rule: NEVER Report Done Without Verifying

After any do-file edit or run, ALWAYS check the log before reporting success.

## Stata Verification Steps

1. **Run the do-file** in batch mode:
   ```
   /Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp -b do [filename].do
   ```
   Or for SE:
   ```
   /Applications/Stata/StataSE.app/Contents/MacOS/stata-se -b do [filename].do
   ```

2. **Read the log file** at `2. log/[filename].log`

3. **Check for errors:**
   - Search for `r(` followed by a number (e.g., `r(111)`, `r(601)`)
   - Search for `error` (case-insensitive)
   - Check the last 20 lines — errors often appear at the end

4. **Check output was actually created:**
   - For tables: confirm `.tex` file exists in `5. output/tables/`
   - For figures: confirm `.pdf` file exists in `5. output/figures/`
   - Check file modification time — is it newer than the run?

5. **Spot-check results:**
   - For main regressions: are N, R², and coefficients in expected range?
   - For event studies: do pre-period estimates cluster near zero?
   - For tables: do standard errors appear in parentheses?

## LaTeX Verification Steps

1. Compile: `pdflatex main.tex` (twice for references)
2. Check for `! ` errors in compile output
3. Open PDF and verify: tables render, figures load, no overflow text

## Common Stata Error Codes

| Code | Meaning | Fix |
|------|---------|-----|
| r(111) | Variable not found | Check variable name, check merge order |
| r(601) | Dataset not found | Check file path, check working directory |
| r(198) | Invalid syntax | Check command syntax |
| r(2000) | Insufficient memory | Increase memory or use frames efficiently |

## What NEVER to Say

- "The do-file should run fine" → Run it and check
- "The table should be correct" → Open the .tex and verify
- "Looks like it worked" → Read the log
