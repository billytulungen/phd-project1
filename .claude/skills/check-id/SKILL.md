---
name: check-id
description: Check Paper 1 identification validity and robustness readiness using verified Stata logs/tables where possible. Use when: "check identification", "check parallel trends", "validate DiD", "run robustness checks", "check pre-trends", "identification valid?".
argument-hint: "<paper-folder> [base: b2003|b2005|b2008|b2011]"
allowed-tools: ["Read", "Bash", "Glob", "mcp__mcp-stata__create_session", "mcp__mcp-stata__run_command", "mcp__mcp-stata__run_do_file", "mcp__mcp-stata__load_data", "mcp__mcp-stata__find_in_log", "mcp__mcp-stata__get_stored_results", "mcp__mcp-stata__describe", "mcp__mcp-stata__stop_session", "mcp__stata-mcp__stata_do", "mcp__stata-mcp__read_log", "mcp__stata-mcp__get_data_info"]
---

# Check Identification

Audit identification validity for Paper 1. This skill is designed for the actual
Paper 1 file structure and variable names:

- `village_code`
- `year_podes`
- `field_year`
- `id_parent_2003`
- `in_sample`
- `conflict_intergroup`
- `conflict_any`
- `L_mmi_mean`
- `L_D_mmi6`

Do not report any N, coefficient, p-value, or match rate unless it comes from a
Stata log, stored result, table, or dataset metadata call.

---

## Inputs

- `$0`: paper folder, usually `2. paper 1`
- `$1`: optional base suffix, default `b2003`
  - allowed examples: `b2003`, `b2005`, `b2008`, `b2011`

Main analysis datasets commonly live at:

```text
/Users/billytulungen/PhD Project/$0/4. cleandata/podes_mmi_$1.dta
```

If this file is not found, search `4. cleandata/` for `podes_mmi_*.dta` and ask
the user which base to audit.

---

## Step 1: Confirm Dataset Metadata

Prefer stateless `stata-mcp` when available:

```text
mcp__stata-mcp__get_data_info(
  path="/Users/billytulungen/PhD Project/$0/4. cleandata/podes_mmi_$1.dta"
)
```

Confirm these variables exist:

- `village_code`
- `year_podes`
- `field_year`
- `id_parent_2003`
- `in_sample`
- `conflict_intergroup` or `conflict_any`
- `L_mmi_mean`
- `L_D_mmi6` where threshold regressions are expected

Flag as Critical if:

- `mmi_mean` is present but lagged exposure is missing;
- `year`/`village_id` are used instead of canonical names without a documented
  compatibility layer;
- `year_podes == 2003` is used as field year instead of 2002.

---

## Step 2: Inspect Existing Identification Outputs

Before running anything, inventory existing outputs:

```bash
ls "$0/5. output/tables"/tab_*event* "$0/5. output/tables"/tab_*staggered* "$0/5. output/tables"/tab_*robust* 2>/dev/null
ls "$0/2. log"/*.log 2>/dev/null
```

Look for:

- event-study/pre-trend output;
- TWFE main tables;
- CS(2021)/staggered DiD tables;
- DCDH/staggered alternatives if used;
- PGA/MMI robustness;
- ACLED robustness;
- placebo/falsification;
- clustering and Conley/spatial HAC.

---

## Step 3: Run or Re-run Identification Do-files Only When Appropriate

If logs/tables are stale or missing, run the relevant do-file via MCP. Prefer
the project's own do-files over ad hoc commands:

```text
mcp__stata-mcp__stata_do(
  dofile_path="/Users/billytulungen/PhD Project/$0/1. dofiles/07_analysis_staggered.do"
)
mcp__stata-mcp__read_log(
  file_path="/Users/billytulungen/PhD Project/$0/2. log/07_analysis_staggered.log"
)
```

If the project uses a differently named identification do-file, locate it first
with `Glob`/`Bash` and report the exact file used.

Do not create a new event-study specification unless the user asks. If a quick
ad hoc check is necessary, use a temporary do-file and clearly label it as a
diagnostic, not a production result.

---

## Step 4: Required Identification Audit

Report each item as `PASS`, `FAIL`, `MISSING`, or `BELUM TERVERIFIKASI`.

| Check | Required evidence |
|---|---|
| Lagged treatment | Regression uses `L_mmi_mean` or `L_D_mmi6`, not contemporaneous `mmi_mean`. |
| Field timing | PODES 2003 is treated as field year 2002; MMI window follows field timing. |
| Fixed effects | Main LPM absorbs `village_code` and `year_podes`. |
| Clustering | Baseline clusters at `village_code`; alternatives documented. |
| Pre-trend/event study | Leads are reported and interpreted; do not assume pass without coefficients/p-values. |
| Staggered DiD | TWFE compared with CS(2021), DCDH, or other staggered-robust estimator where relevant. |
| Alternative exposure | MMI continuous and MMI threshold; PGA/PGV or PGA-implied MMI robustness if available. |
| Alternative outcome | ACLED robustness for 2018/2021/2024 overlap if available. |
| SUTVA/placebo | Placebo geography, low-risk zone, volcanic hazard, or neighbor/spillover test if available. |
| Geographic crosswalk | `id_parent_2003`, match rates, and pemekaran risks documented. |
| Mechanism timing | Mechanisms are estimated as outcomes, not included as bad post-treatment controls. |

---

## Step 5: Robustness Inventory

Check the following expected file patterns. Report exact files found and missing.

| Robustness | Pattern examples |
|---|---|
| Main TWFE | `tab_main*.tex` |
| MMI threshold/exposure definition | `tab_main_expdef*.tex`, `tab_robust_mmi*.tex` |
| PGA/PGA-implied MMI | `tab_robust_pga*.tex` |
| Staggered DiD | `tab_staggered*.tex`, `tab_csdid*.csv`, `tab_dcdh*.tex` |
| ACLED | `tab_acled*.tex`, `tab_robust_acled*.tex` |
| Balanced/drop attrition | `tab_robust_balanced*.tex`, `tab_robust_dropat*.tex` |
| Alternative clustering | `tab_robust_cluster*.tex` |
| Placebo/forward placebo | `tab_robust_fwdplacebo*.tex`, `tab_placebo*.tex` |
| Conley/spatial HAC | `tab_conley*.tex` or log evidence |

---

## Step 6: Report Format

```markdown
# Identification Audit: Paper 1

## Dataset Checked
- Dataset:
- Metadata source:
- Variables present:
- Critical missing variables:

## Core Identification
| Check | Status | Evidence | Risk/Fix |
|---|---|---|---|

## Robustness Inventory
| Robustness | Status | Files/logs checked |
|---|---|---|

## Main Concerns
Critical:
1. ...

Major:
1. ...

Minor:
1. ...

## Verdict
IDENTIFICATION SUPPORTED / INCOMPLETE / CONCERNS FLAGGED

All numbers reported above are from verified logs/tables/metadata. Anything not
verified is explicitly marked `BELUM TERVERIFIKASI`.
```

---

## Red Flags

Stop and alert the user if:

- any main regression uses contemporaneous `mmi_mean`;
- PODES 2003 is treated as calendar year 2003 for field timing;
- `L.varname` is used naively for unequally spaced PODES-wave lags;
- TWFE and staggered-robust estimators have opposite signs without discussion;
- mechanism variables are included as controls in total-effect regressions;
- fewer than the core robustness categories are documented.

