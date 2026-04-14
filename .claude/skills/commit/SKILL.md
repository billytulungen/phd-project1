---
name: commit
description: Stage, commit, and optionally push changes to git with a structured commit message. Use when: "commit", "save progress", "git commit", "push changes", "commit and push".
argument-hint: "[commit message]"
allowed-tools: ["Bash", "Read"]
---

# Commit Changes

Stages relevant files, creates a structured commit message, and optionally pushes.

## Safety Rules
- NEVER commit raw data files (`.dta`, `.csv` > 10MB, `.xlsx` > 10MB)
- NEVER commit Stata log files (`*.log`) — these are outputs, not source
- NEVER force push
- NEVER commit without showing the user a diff summary first

## Steps

### Step 1: Check status
```bash
cd "/Users/billytulungen/PhD Project" && git status
```

### Step 2: Show diff summary
```bash
git diff --stat HEAD
```
Present to user: which files changed, how many lines added/removed.

### Step 3: Stage appropriate files
Stage source files (do-files, tex files, scripts):
```bash
git add "**/*.do" "**/*.tex" "**/*.py" "**/*.R" "**/*.md"
```
Do NOT stage:
- `*.log` files
- `*.dta` files (raw data)
- `5. output/` directory (generated, not source)
- `*.pdf` figures (generated)

If user wants to stage specific files, stage those explicitly.

### Step 4: Draft commit message
If `$ARGUMENTS` provided, use that as message.
Otherwise, draft based on `git diff --stat`:
- Prefix: `feat:` (new analysis), `fix:` (bug fix), `data:` (data cleaning), `paper:` (writing), `robustness:` (robustness checks)
- Body: what changed and why (1-2 sentences)

### Step 5: Show proposed commit
Present the proposed commit message and staged files. Ask for confirmation.

### Step 6: Commit
```bash
git commit -m "[message]"
```

### Step 7: Push (ask first)
Ask: "Push to remote as well?"
If yes:
```bash
git push
```

## Commit Message Conventions
```
feat: add staggered DiD estimates for Paper 2 main results
data: harmonize PODES 2018 village codes for pemekaran
fix: correct lag structure for mechanism covariates
robustness: add Conley SEs and kabupaten-level clustering
paper: draft Section 5 (empirical strategy)
```
