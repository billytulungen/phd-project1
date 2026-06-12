---
name: strategic-revision
description: Use when the user provides referee reports, promotor comments, seminar feedback, editor letters, or asks for a revision plan with priorities, dependencies, execution blocks, conflicts, and collateral risks.
argument-hint: "<feedback-files-or-comments>"
---

# Strategic Revision

Turn feedback into an actionable revision plan. Do not merely summarize
comments. The output should tell the author what to do, in what order, and what
depends on what.

## Inputs

- Referee reports, editor letters, promotor comments, seminar notes, or the
  user's bullet-point feedback.
- Paper files, tables, logs, or appendices when needed to verify whether a
  comment is already addressed.

## Workflow

1. Parse feedback into discrete tasks.
2. Classify each task.
3. Identify dependencies and blockers.
4. Detect conflicts across comments.
5. Identify collateral risks.
6. Group tasks into execution blocks.
7. Produce a concise author-facing plan.

## Task Types

Use these labels:

- `data`
- `empirical`
- `identification`
- `robustness`
- `mechanism`
- `literature`
- `writing`
- `editorial`
- `replication`
- `author_decision`

## Output

1. **Executive Revision Strategy**
   - What is the revision trying to accomplish?

2. **Critical Path**
   - Tasks that block many other tasks.

3. **Task Table**
   - `task_id`
   - `source_comment`
   - `task`
   - `task_type`
   - `priority`: critical/high/medium/low
   - `depends_on`
   - `owner`: author/data/code/writing/literature
   - `collateral_risk`
   - `output_file_or_section`

4. **Execution Blocks**
   - Block A: can start now.
   - Block B: waits on data/code.
   - Block C: waits on results.
   - Block D: final writing/editorial pass.

5. **Conflicts and Tradeoffs**
   - Where comments point in different directions.
   - What author decision is required.

6. **Do-Not-Do List**
   - Revisions that would overclaim, break identification, or distract from the
     paper's central question.

7. **Next 10 Actions**
   - Ordered list for the next work session.

## Paper 1 Rules

- Do not accept a requested mechanism unless it is traceable, comparable, and
  theoretically justified.
- Do not turn post-treatment mechanisms into controls for the total effect.
- If feedback requests a broad disaster/conflict/social-capital paper, preserve
  the central Paper 1 question unless the author explicitly changes scope.
- If a task needs unavailable confidential data, mark it as blocked by data
  access rather than inventing a workaround.
