---
name: run-analysis
description: Run Stata do-files in numbered sequence (00→11) for a paper using Stata MCP, check logs for errors, and report results. Use when: "run the analysis", "run do-files", "run paper 1/2 pipeline", "execute do-files in order", "run stata analysis".
argument-hint: "<paper-folder> [start_num] [end_num]"
allowed-tools: ["Read", "Bash", "Glob", "mcp__mcp-stata__create_session", "mcp__mcp-stata__run_do_file", "mcp__mcp-stata__run_do_file_background", "mcp__mcp-stata__find_in_log", "mcp__mcp-stata__read_log", "mcp__mcp-stata__get_stored_results", "mcp__mcp-stata__stop_session", "mcp__stata-mcp__stata_do", "mcp__stata-mcp__read_log"]
---

# Run Analysis Pipeline

Runs Stata do-files in order using the Stata MCP (preferred over bash).
Checks each log for errors. Reports summary of results.

## Arguments
- `$0` — paper folder (e.g., "2. paper 1" or "3. paper 2")
- `$1` — (optional) start do-file number (default: 00)
- `$2` — (optional) end do-file number (default: 11)

## Steps

### Step 1: Locate do-files
Find all `.do` files in `$0/1. do/` or `$0/1. dofiles/` matching `[0-9][0-9]_*.do`,
sorted numerically. Filter to range [$1, $2] if provided.

### Step 2: Create Stata MCP session
```
mcp__mcp-stata__create_session → session_id
```
If MCP unavailable, fall back to bash:
`/Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp -b do [file]`

### Step 3: Check for 00_master.do
If `00_master.do` exists AND no range specified: run it (it orchestrates all others).
Otherwise run each do-file individually in sequence.

### Step 4: Run each do-file via MCP
For each do-file (with absolute path):
```
mcp__mcp-stata__run_do_file(
  path="/Users/billytulungen/PhD Project/$0/1. dofiles/[filename].do",
  session_id=session_id
)
```
For do-files estimated to take >5 min (e.g., GIS merge, panel construction):
```
mcp__mcp-stata__run_do_file_background(path=..., session_id=...)
→ poll mcp__mcp-stata__get_task_status until complete
```

### Step 5: Check each log for errors
After each do-file:
```
mcp__mcp-stata__find_in_log(session_id=session_id, search="r(")
mcp__mcp-stata__find_in_log(session_id=session_id, search="error")
```
If error found: STOP. Report error with line number. Do not run subsequent files.

### Step 6: Capture regression results (if analysis do-files ran)
After `06_analysis_main.do` or `07_analysis_staggered.do`:
```
mcp__mcp-stata__get_stored_results(session_id=session_id)
```
Report: N, main coefficient (β on L1_mmi_mean), SE, p-value.

### Step 7: Verify output files were created
Check that expected files exist:
- Tables: `$0/5. output/tables/*.tex`
- Figures: `$0/5. output/figures/*.pdf`

### Step 8: Cleanup
```
mcp__mcp-stata__stop_session(session_id=session_id)
```

### Step 9: Report
Summarize:
- Which do-files ran successfully ✓
- Any errors (with error code and line) ✗
- Key regression result (if applicable): β = X.XXX (SE = X.XXX, p = X.XX, N = XX,XXX)
- Output files created
- Quality score (per quality-gates rule)
