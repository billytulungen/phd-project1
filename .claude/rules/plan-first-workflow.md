# Plan-First Workflow

## When to Enter Plan Mode

Enter plan mode BEFORE starting any task that:
- Touches more than 1 do-file
- Changes a regression specification
- Generates new tables or figures
- Involves merging or reshaping data
- Requires running Stata in batch mode
- Takes more than ~30 minutes of work

## Threshold: When NOT to Plan

Skip plan mode for:
- Single-file edits (typo fix, comment, header update)
- Quick literature lookup
- Explaining existing code
- Adding a comment or label

## Plan Format

Every plan must include:
1. **Goal** — what we're trying to achieve (one sentence)
2. **Files touched** — which do-files, data files, output files
3. **Steps** — numbered sequence of actions
4. **Verification** — how we'll confirm it worked (check log, check output)
5. **Risks** — what could go wrong (data not loading, merge issues, etc.)

## Save Plans

Save plan to: `quality_reports/plans/YYYY-MM-DD_[description].md`

## Context Preservation

After plan approval, write an initial session log entry while context is fresh:
- What the goal is
- Why this approach was chosen
- Any alternatives rejected

Save to: `quality_reports/session_logs/YYYY-MM-DD_[description].md`
