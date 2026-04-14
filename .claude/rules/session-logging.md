# Session Logging Protocol

Session logs capture the "why" behind decisions — git commits capture "what".
Logs survive context compression. Write to `quality_reports/session_logs/`.

## Three Logging Triggers

### 1. After Plan Approval (create log)
Create `quality_reports/session_logs/YYYY-MM-DD_[task-description].md` with:
- **Goal:** What we're trying to do
- **Approach chosen:** Why this specific plan
- **Alternatives rejected:** And why they were rejected
- **Key assumptions:** Data structure, spec, output format

### 2. During Implementation (append entries)
Append 1–3 line entries immediately when:
- A design decision is made (e.g., "decided to lag by 2 periods instead of 1 because...")
- An unexpected problem is discovered (e.g., "merge drops 15% obs — investigate later")
- The approach deviates from the plan

DO NOT wait until session end to write. Context gets compressed as session progresses.

### 3. At Session End (add final section)
Append a `## Session End` section with:
- What was accomplished (done / partially done / blocked)
- Open questions for next session
- Any [LEARN] tags to add to MEMORY.md

## Log Format

```markdown
# Session Log: [Task Description]
Date: YYYY-MM-DD
Plan: quality_reports/plans/YYYY-MM-DD_[plan].md

## Goal
[One sentence]

## Approach
[Why this approach]

## Decisions Log
- [HH:MM] [Decision or discovery]
- [HH:MM] [Next entry...]

## Session End
Status: [Done / Partial / Blocked]
Open questions:
- ...
LEARN tags:
- [LEARN:category] [Note]
```
