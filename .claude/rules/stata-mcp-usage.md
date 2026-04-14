---
paths:
  - "**/*.do"
  - "**/*.dta"
  - "**/4. cleandata/**"
  - "**/5. output/**"
  - "**/2. log/**"
---

# Stata MCP Usage

Two Stata MCP servers are connected. ALWAYS prefer them over bash Stata commands.
They provide real-time feedback, no batch-mode guessing, and direct data access.

## Which MCP to Use

### mcp-stata (preferred — interactive sessions)
Start with `mcp__mcp-stata__create_session`, then use session_id for all subsequent calls.

| Tool | When to use |
|------|-------------|
| `mcp__mcp-stata__create_session` | Start of any Stata work block |
| `mcp__mcp-stata__run_do_file` | Run a .do file |
| `mcp__mcp-stata__run_do_file_background` | Long-running do-files (GIS merge, panel construction) |
| `mcp__mcp-stata__run_command` | Single Stata command (quick check, inline regression) |
| `mcp__mcp-stata__read_log` | Read session output |
| `mcp__mcp-stata__find_in_log` | Search log for `r(` errors or specific output |
| `mcp__mcp-stata__load_data` | Load a .dta file into session |
| `mcp__mcp-stata__describe` | `describe` equivalent — variable list + metadata |
| `mcp__mcp-stata__codebook` | `codebook` for specific variables |
| `mcp__mcp-stata__get_variable_list` | List all variables in loaded dataset |
| `mcp__mcp-stata__get_stored_results` | Get e(), r() after any estimation command |
| `mcp__mcp-stata__get_data` | Return data as JSON for inspection |
| `mcp__mcp-stata__list_graphs` | List graphs in session |
| `mcp__mcp-stata__export_graph` | Export a graph to file |
| `mcp__mcp-stata__stop_session` | Clean up when done |

### stata-mcp (simpler fallback)
Use when mcp-stata session creation fails, or for one-off tasks.

| Tool | When to use |
|------|-------------|
| `mcp__stata-mcp__stata_do` | Run a do-file (no session needed) |
| `mcp__stata-mcp__read_log` | Read a log file by path |
| `mcp__stata-mcp__get_data_info` | Quick dataset metadata |
| `mcp__stata-mcp__help` | Stata help for a command |
| `mcp__stata-mcp__ado_package_install` | Install SSC packages |

## Standard Workflow

### Running a do-file
```
1. mcp__mcp-stata__create_session → get session_id
2. mcp__mcp-stata__run_do_file(path="1. dofiles/06_analysis_main.do", session_id=...)
3. mcp__mcp-stata__find_in_log(session_id=..., search="r(") → check for errors
4. mcp__mcp-stata__get_stored_results(session_id=...) → get regression output
5. mcp__mcp-stata__stop_session(session_id=...)
```

### Quick inline check
```
1. mcp__mcp-stata__create_session → session_id
2. mcp__mcp-stata__run_command(session_id=..., command="use 4. cleandata/analysis_panel.dta")
3. mcp__mcp-stata__run_command(session_id=..., command="reghdfe conflict L1_mmi_mean $controls, absorb(village_id year) vce(cluster village_id)")
4. mcp__mcp-stata__get_stored_results(session_id=...) → e(b), e(N), e(r2)
```

### Inspecting a dataset
```
1. mcp__mcp-stata__create_session → session_id
2. mcp__mcp-stata__load_data(session_id=..., path="4. cleandata/analysis_panel.dta")
3. mcp__mcp-stata__describe(session_id=...) → variable list, N, obs
4. mcp__mcp-stata__codebook(session_id=..., variables="conflict mmi_mean L_mmi_mean in_sample")
```

## Rules

- ALWAYS use mcp-stata over `Bash(stata-mp -b do ...)` — MCP gives real-time results
- ALWAYS check `find_in_log` for `r(` patterns after running a do-file
- ALWAYS call `stop_session` when done to free resources
- For background tasks (>5 min): use `run_do_file_background` + poll `get_task_status`
- Working directory for MCP: set to paper root in the do-file header, or pass absolute paths

## Error Codes Quick Reference (from log)

| Code | Meaning |
|------|---------|
| r(111) | Variable not found |
| r(601) | File not found |
| r(198) | Invalid syntax |
| r(2000) | Insufficient memory |
| r(3000) | Mata error |
