---
name: make-tables
description: Run the Stata→LaTeX→Word table export pipeline. Use when: "export tables", "make tables", "generate LaTeX tables", "export to Word", "run 11_export_tables", "update output tables".
argument-hint: "<paper-folder>"
allowed-tools: ["Read", "Bash", "Glob"]
---

# Make Tables Pipeline

Runs `11_export_tables.do` (and `10_figures.do` if needed), verifies LaTeX and Word
output, and reports what was created.

## Steps

### Step 1: Locate export do-files
Find in `$0/1. do/` or `$0/1. dofiles/`:
- `11_export_tables.do` — table export (always run)
- `10_figures.do` — figure export (run if figures are stale)

### Step 2: Run table export
```bash
cd "$0" && /Applications/StataNow/StataMP.app/Contents/MacOS/stata-mp -b do "1. do/11_export_tables.do"
```

### Step 3: Check log
Read `2. log/11_export_tables.log` for errors.

### Step 4: Verify LaTeX tables
For each `.tex` file in `5. output/tables/`:
- Confirm it exists and is non-empty
- Check it contains `\begin{tabular}` (not truncated)
- Check significance stars are present (*, **, ***)
- Check standard errors appear in parentheses
- Check note line mentions "clustered at village level"

### Step 5: Verify Word output
For each `.docx` file in `5. output/drafts/`:
- Confirm it exists and was recently modified

### Step 6: Copy to LaTeX paper folder
If `6. paper/tables/` exists:
- Copy updated `.tex` files from `5. output/tables/` → `6. paper/tables/`
- Copy updated `.pdf` figures from `5. output/figures/` → `6. paper/figures/`

### Step 7: Compile LaTeX (if paper exists)
If `6. paper/main.tex` exists:
```bash
cd "$0/6. paper" && pdflatex main.tex && pdflatex main.tex
```
Check compile output for `! ` errors.

### Step 8: Report
List all tables and figures created, with file sizes and modification times.
Flag any that are empty or look malformed.

## Checklist for Each Table
- [ ] File exists in `5. output/tables/`
- [ ] Contains booktabs formatting (`\toprule`, `\midrule`, `\bottomrule`)
- [ ] N (observations) row present
- [ ] Standard errors in parentheses
- [ ] Significance stars correct (* 0.1, ** 0.05, *** 0.01)
- [ ] Note line: "Standard errors clustered at village level"
- [ ] FE row: "Village FE: Yes, Year FE: Yes"
