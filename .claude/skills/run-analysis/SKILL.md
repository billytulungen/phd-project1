---
name: run-analysis
description: Run Stata do-files in numbered sequence (00→11) for a paper, check logs for errors, and report results. Use when: "run the analysis", "run do-files", "run paper 1/2 pipeline", "execute do-files in order", "run stata analysis".
argument-hint: "<paper-folder> [start_num] [end_num]"
allowed-tools: ["Read", "Bash", "Glob"]
---

# Run Analysis Pipeline

Runs Stata do-files in order for a given paper, checks each log for errors,
and reports a summary.

## Arguments
- `$0` — paper folder (e.g., "3. paper 2" or "2. paper 1")
- `$1` — (optional) start do-file number (default: 00)
- `$2` — (optional) end do-file number (default: 11)

## Steps

### Step 1: Locate do-files
Find all `.do` files in `$0/1. do/` or `$0/1. dofiles/` matching pattern `[0-9][0-9]_*.do`,
sorted numerically. If `$1` and `$2` provided, filter to that range.

### Step 2: Check for 00_master.do
If `00_master.do` exists, prefer running it (it orchestrates all others).
If user specified a range, run each do-file individually.

### Step 3: Run each do-file
For each do-file in order:
```bash
/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp -b do "[dofile_path]"
```
If StataMP not available, try StataSE:
```bash
/Applications/Stata/StataSE.app/Contents/MacOS/stata-se -b do "[dofile_path]"
```

### Step 4: Check log for errors
After each do-file, read `2. log/[filename].log`:
- Search for `r(` error codes
- Search for `error` (case-insensitive)
- Note the last N observations processed (for merge validation)

If error found: STOP, report the error, do not run subsequent do-files.

### Step 5: Verify output
After successful run, check that expected outputs exist:
- Tables in `5. output/tables/`
- Figures in `5. output/figures/`
- Report which files were created/updated

### Step 6: Report
Summarize:
- Which do-files ran successfully
- Any errors found (with line number from log)
- Outputs created
- Any warnings (e.g., merges with unexpected non-matches)

## Common Issues
- **r(601) file not found:** Check working directory — do-file may use relative paths, 
  needs to run from paper root, not project root
- **Stata not found:** Try alternative path or ask user to confirm Stata installation path
- **Log not created:** Do-file may have exited before `log using` — check for syntax errors
