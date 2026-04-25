---
paths:
  - "**/*.do"
  - "**/*.py"
  - "**/*.r"
  - "**/*.R"
  - "**/*.tex"
  - "**/5. output/**"
---

# Verification Protocol

## The Prime Directive

**Every number reported to the user must come from an actual tool execution.**
**Never report, estimate, or assume a result without running the code first.**

This applies to:
- Observation counts (N)
- Regression coefficients and standard errors
- R², p-values, F-statistics
- Merge match rates
- Row/column counts from Python
- Any output that could be verified by running code

---

## Forbidden Phrases

These phrases signal an assumption, not a verified result. NEVER use them:

| Forbidden | Why it's wrong | What to do instead |
|-----------|---------------|-------------------|
| "The do-file should run fine" | Should ≠ does | Run it, read the log |
| "This will produce ~N obs" | Estimate ≠ actual | Run `count`, report exact N |
| "The coefficient is likely positive" | Likely ≠ confirmed | Run the regression |
| "It looks like it worked" | Looks ≠ verified | Read the log |
| "The merge should be clean" | Should ≠ checked | Check `_merge` counts |
| "Based on the code, the result is..." | Reading ≠ running | Run the code |
| "This should output X rows" | Should ≠ actual | Run the script, check output |
| "I believe the result is correct" | Belief ≠ evidence | Verify with MCP |

---

## Mandatory Verification Steps

### After ANY Stata do-file edit or run

1. **Run via MCP** (never assume a prior run is still valid after an edit):
   ```
   mcp__stata-mcp__stata_do(dofile_path="[absolute path]")
   ```

2. **Read the log** — always, every time:
   ```
   mcp__stata-mcp__read_log(file_path="[absolute log path]")
   ```

3. **Check for errors** — search for:
   - Any `r(NNN)` pattern → stop and fix
   - Any line containing "error" (case-insensitive) → investigate
   - Last 30 lines — Stata errors often appear at the end

4. **Extract and report actual numbers:**
   - Report exact N from the log (e.g., `count` output), not an estimate
   - Report actual coefficient values from `reghdfe` output
   - Report actual merge counts from `count if _merge == X`

5. **Check output was created:**
   ```bash
   ls -la "5. output/tables/tab_[name].tex"   # exists AND newer than run time?
   ```

### After ANY Python GIS script run

1. **Run via Bash** with the correct environment:
   ```bash
   source /Users/billytulungen/gis-env/bin/activate && python3 "[script.py]"
   ```

2. **Read script output** — every `log.info` line matters:
   - N rows in input shapefile
   - N rows after spatial join
   - N unmatched villages (must be < 5%)
   - Output file path and size

3. **Verify output file exists and has content:**
   ```bash
   wc -l "4. cleandata/mmi_panel_raw.csv"
   head -3 "4. cleandata/mmi_panel_raw.csv"
   ```

4. **Spot-check key values:** sample a few rows and verify they are plausible

### After ANY R script run

1. **Run via Bash:**
   ```bash
   Rscript "[script.R]"
   ```

2. **Read console output** — every `cat()` and `message()` matters
3. **Verify output file exists** and has expected dimensions

---

## What to Report to the User

When reporting results, always include the source:

```
✅ Verified via Stata MCP (stata_do + read_log):
   N total obs: 443,744
   N in_sample: 301,280
   L_mmi_mean coefficient: 0.023 (SE = 0.008, p < 0.01)

✅ Verified via Python run:
   mmi_panel_raw.csv: 57,989 rows × 6 cols
   Unmatched villages: 0.8% (below 5% threshold)
```

Never:
```
❌ The dataset should have around 300,000 obs.
❌ The coefficient is probably positive given the literature.
❌ The merge looks clean based on the code.
```

---

## LaTeX Verification

After any table or figure generation:

1. Compile: `pdflatex main.tex` (twice for cross-references)
2. Check for `! ` errors in compile output
3. Open the PDF — visually confirm tables render, figures load, no overflow
4. Check the `.tex` file directly — are SE in parentheses? Stars present?

---

## Common Stata Error Codes

| Code | Meaning | Fix |
|------|---------|-----|
| `r(4)` | Data in memory when `unicode encoding set` called | Add `clear` or `clear all` before `unicode` line |
| `r(111)` | Variable not found | Check variable name; check merge order |
| `r(601)` | File not found | Check working directory; check path |
| `r(198)` | Invalid syntax | Check command syntax |
| `r(2000)` | Insufficient memory | Use frames; reduce obs in memory |
| `r(3000)` | Mata error | Check `reghdfe`/`csdid` installation |

---

## The Standard: AEA Data Editor Level

Imagine the AEA Data Editor trying to replicate your results.
They will run the code and check every number.
Your verification must be at the same standard — run first, report second.
