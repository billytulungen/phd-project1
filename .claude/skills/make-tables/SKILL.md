---
name: make-tables
description: Run the Stata→LaTeX→Word table export pipeline using Stata MCP. Use when: "export tables", "make tables", "generate LaTeX tables", "export to Word", "run 11_export_tables", "update output tables".
argument-hint: "<paper-folder>"
allowed-tools: ["Read", "Bash", "Glob", "mcp__mcp-stata__create_session", "mcp__mcp-stata__run_do_file", "mcp__mcp-stata__find_in_log", "mcp__mcp-stata__get_stored_results", "mcp__mcp-stata__stop_session", "mcp__stata-mcp__stata_do", "mcp__stata-mcp__read_log"]
---

# Make Tables Pipeline

Runs `11_export_tables.do` (and `10_figures.do` if needed) via Stata MCP,
verifies LaTeX and Word output, copies to paper folder, and reports results.

## Steps

### Step 1: Create Stata MCP session
```
mcp__mcp-stata__create_session → session_id
```

### Step 2: Run table export do-file
```
mcp__mcp-stata__run_do_file(
  path="/Users/billytulungen/PhD Project/$0/1. dofiles/11_export_tables.do",
  session_id=session_id
)
```

### Step 3: Check log for errors
```
mcp__mcp-stata__find_in_log(session_id=..., search="r(")
mcp__mcp-stata__find_in_log(session_id=..., search="error")
```

### Step 4: Run figures do-file (if figures are stale or missing)
```
mcp__mcp-stata__run_do_file(
  path="/Users/billytulungen/PhD Project/$0/1. dofiles/10_figures.do",
  session_id=session_id
)
```

### Step 5: Verify LaTeX tables
For each `.tex` in `$0/5. output/tables/`, read and check:
- Contains `\begin{tabular}` (not truncated)
- Contains significance stars (`***`, `**`, `*`)
- Standard errors in parentheses
- Note line: "Standard errors clustered at village level"
- FE indicators: "Village FE: Yes, Year FE: Yes"
- N row present

Report any table failing these checks as CRITICAL.

### Step 6: Copy to LaTeX paper folder
```bash
cp "$0/5. output/tables/"*.tex "$0/6. paper/tables/"
cp "$0/5. output/figures/"*.pdf "$0/6. paper/figures/"
```

### Step 7: Compile LaTeX (if `6. paper/main.tex` exists)
```bash
cd "$0/6. paper" && pdflatex -interaction=nonstopmode main.tex && pdflatex -interaction=nonstopmode main.tex
```
Check for `! ` errors in compile output.

### Step 8: Cleanup
```
mcp__mcp-stata__stop_session(session_id=session_id)
```

### Step 9: Report
List all tables and figures created with:
- File name, size, modification time
- Quality check result (PASS / WARN / FAIL)
- Overall quality score per quality-gates rubric

## Quality Checklist Per Table
- [ ] File exists in `5. output/tables/`
- [ ] `\toprule`, `\midrule`, `\bottomrule` (booktabs)
- [ ] N row present with integer formatting
- [ ] SE in parentheses
- [ ] Stars: `* 0.1 ** 0.05 *** 0.01`
- [ ] Note: "clustered at village level"
- [ ] No manual edits (modification time matches do-file run time)
