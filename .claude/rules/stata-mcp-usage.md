---
paths:
  - "**/*.do"
  - "**/*.dta"
  - "**/4. cleandata/**"
  - "**/5. output/**"
  - "**/2. log/**"
---

# Stata MCP Usage

Two Stata MCP servers are available. Choose based on task type and stability needs.
Never use `Bash(stata-mp -b do ...)` when an MCP tool can do the job.

---

## Server Comparison

| | `mcp-stata` | `stata-mcp` |
|--|-------------|-------------|
| Mode | Session-based (persistent) | Stateless (one-shot) |
| Setup | `create_session` → use `session_id` | No setup needed |
| Reliability | Moderate — can disconnect mid-session | High — simpler, more stable |
| Best for | Multi-step interactive workflows | Single do-file runs, log reads |
| Failure risk | Session may drop on long-running tasks | Very low |
| Real-time output | Yes | Yes |

**Practical rule:** Use `stata-mcp` for running do-files. Use `mcp-stata` sessions only
when you need to run multiple sequential commands and inspect intermediate results.

---

## Tool Reference

### `mcp-stata` tools (session-based)

| Tool | When to use |
|------|-------------|
| `mcp__mcp-stata__create_session` | Start a multi-step Stata work block |
| `mcp__mcp-stata__run_do_file` | Run a .do file in a session |
| `mcp__mcp-stata__run_command` | Single Stata command (quick check, inline query) |
| `mcp__mcp-stata__find_in_log` | Search session log for `r(` errors or output |
| `mcp__mcp-stata__load_data` | Load a .dta file into session |
| `mcp__mcp-stata__describe` | `describe` — variable list + metadata |
| `mcp__mcp-stata__get_stored_results` | Get `e()`, `r()` after any estimation command |
| `mcp__mcp-stata__get_data` | Return data as JSON for inspection |
| `mcp__mcp-stata__stop_session` | **Always call this when done** — frees resources |

### `stata-mcp` tools (stateless — preferred for reliability)

| Tool | When to use |
|------|-------------|
| `mcp__stata-mcp__stata_do` | Run a do-file (no session needed) |
| `mcp__stata-mcp__read_log` | Read a log file by absolute path |
| `mcp__stata-mcp__get_data_info` | Quick dataset metadata (N, vars, labels) |
| `mcp__stata-mcp__help` | Stata help for a command |
| `mcp__stata-mcp__ado_package_install` | Install SSC packages |

**Security note:** `stata-mcp` blocks `shell` and raw `do` string commands for safety.
Use `stata_do` with a file path, not inline code strings.

---

## Standard Workflows

### Run a do-file and check for errors (preferred pattern)
```
1. mcp__stata-mcp__stata_do(path="1. dofiles/06_analysis_main.do")
2. mcp__stata-mcp__read_log(path="/Users/billytulungen/PhD Project/2. paper 1/2. log/06_analysis_main.log")
3. Scan log for: r(NNN) patterns, "error", "(error)"
4. If clean: report done. If error: fix and re-run.
```

### Multi-step interactive session (use only when needed)
```
1. mcp__mcp-stata__create_session → session_id
2. mcp__mcp-stata__run_command(session_id=..., command="cd '/Users/billytulungen/PhD Project/2. paper 1'")
3. mcp__mcp-stata__run_command(session_id=..., command="use '4. cleandata/podes_mmi_b2003.dta', clear")
4. mcp__mcp-stata__describe(session_id=...)
5. mcp__mcp-stata__run_command(session_id=..., command="count if in_sample == 1")
6. mcp__mcp-stata__stop_session(session_id=...)   ← NEVER forget this
```

### Inspect a dataset
```
1. mcp__stata-mcp__get_data_info(path="/Users/billytulungen/PhD Project/2. paper 1/4. cleandata/podes_mmi_b2003.dta")
```
Or for more detail (variable list, labels):
```
1. mcp__mcp-stata__create_session → session_id
2. mcp__mcp-stata__load_data(session_id=..., path="4. cleandata/podes_mmi_b2003.dta")
3. mcp__mcp-stata__describe(session_id=...)
4. mcp__mcp-stata__stop_session(session_id=...)
```

### Quick inline regression check
```
1. mcp__mcp-stata__create_session → session_id
2. mcp__mcp-stata__run_command(session_id=..., command="cd '/Users/billytulungen/PhD Project/2. paper 1'")
3. mcp__mcp-stata__run_command(session_id=..., command="use '4. cleandata/podes_mmi_b2003.dta', clear")
4. mcp__mcp-stata__run_command(session_id=..., command="reghdfe conflict_intergroup L_mmi_mean L_pop L_internet, absorb(village_code year_podes) vce(cluster village_code)")
5. mcp__mcp-stata__get_stored_results(session_id=...) → check e(N), e(b), e(V)
6. mcp__mcp-stata__stop_session(session_id=...)
```

---

## Error Recovery

If `mcp-stata` session disconnects mid-run:
1. Do NOT retry with a new session using the old session_id
2. Call `mcp__mcp-stata__stop_session` (may fail — ignore the error)
3. Switch to `stata-mcp` pattern (stateless is more robust)
4. Re-run the do-file via `stata_do` and read the log file

---

## Mandatory Rules

- ALWAYS read the log after any do-file run — never assume success
- ALWAYS search for `r(` in log: `find_in_log(search="r(")` or read full log
- ALWAYS call `stop_session` when done — memory leaks affect subsequent runs
- For do-files > 5 min (e.g., `clean_podes_0024.do`): prefer `stata_do` + `read_log` over interactive session
- Working directory: always set to paper root (`/Users/billytulungen/PhD Project/2. paper 1`) before any relative-path operation

---

## Error Codes Quick Reference

| Code | Meaning | First thing to check |
|------|---------|---------------------|
| `r(111)` | Variable not found | Variable name typo; merge not done yet |
| `r(601)` | File not found | Working directory wrong; path typo |
| `r(198)` | Invalid syntax | Command syntax; missing options |
| `r(4)` | Data in memory when unicode set | Add `clear` before `unicode encoding set` |
| `r(2000)` | Insufficient memory | Reduce dataset or use frames more efficiently |
| `r(3000)` | Mata error | Check `reghdfe` / `csdid` installation |
| `r(459)` | Matrix too large | Reduce number of fixed effects or observations |
